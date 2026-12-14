import os, subprocess
from pathlib import Path

def test_local_install_and_status(tmp_path):
    """AC-001: installed maintenance commands run from ~/.local/bin."""
    repo=Path(__file__).parents[1]; home=tmp_path/"home"; env={**os.environ,"HOME":str(home),"PRODUCT_HARNESS_REPO_PATH":str(repo),"PRODUCT_HARNESS_LOCAL_CHECKOUT":"1"}
    command=[str(repo/"bin/product-harness-install"),"latest"]
    subprocess.run(command,check=True,env=env,text=True,capture_output=True)
    command_dir = home / ".local/bin"
    assert (command_dir / "product-harness-status").is_symlink()
    command_env = {**env, "PATH": f"{command_dir}:{env['PATH']}"}
    assert "Repo path:" in subprocess.run(["product-harness-status"],check=True,env=command_env,text=True,capture_output=True).stdout
    root=home/".agents/skills"; namespace=root/"product-discovery-harness"
    # Skills sit directly under the skills root so agents discover them (one level deep).
    assert sorted(p.name for p in root.iterdir() if (p/"SKILL.md").exists()) == ["product-deliver","product-resume","product-think"]
    assert not any((p/"SKILL.md").exists() for p in namespace.iterdir())
    link=root/"product-resume"; assert link.is_symlink()
    link.unlink(); subprocess.run(command,check=True,env=env,text=True,capture_output=True); assert link.is_symlink()
    # Links to skills a previous version shipped are removed on reinstall, top-level or nested.
    stale=root/"product-talk"; stale.symlink_to(repo/"skills/talk")
    nested=namespace/"product-think"; nested.symlink_to(repo/"skills/think")
    subprocess.run(command,check=True,env=env,text=True,capture_output=True)
    assert not stale.is_symlink() and not nested.is_symlink()
    # A same-named skill the user owns is never replaced.
    (root/"product-think").unlink(); (root/"product-think").mkdir(); (root/"product-think"/"SKILL.md").write_text("mine")
    result=subprocess.run(command,check=True,env=env,text=True,capture_output=True)
    assert "skipping product-think" in result.stderr and (root/"product-think"/"SKILL.md").read_text() == "mine"
    assert "Repo path:" in subprocess.run([str(repo/"bin/product-harness-status")],check=True,env=env,text=True,capture_output=True).stdout
    cli=home/".agents/skills/product-discovery-harness/product-harness"
    target=tmp_path/"target"; target.mkdir()
    result=subprocess.run([str(cli),"setup",str(target)],check=True,env=env,text=True,capture_output=True)
    assert "AGENTS.md" in result.stdout and (target/"product-harness.yml").exists()
    result=subprocess.run([str(cli),"check",str(target)],check=True,env=env,text=True,capture_output=True)
    assert "Memory check passed." in result.stdout


def test_public_installer_runs_the_refreshed_local_installer(tmp_path):
    """AC-002: an existing checkout receives new command-link behavior on reinstall."""
    repo = Path(__file__).parents[1]
    home = tmp_path / "home"
    env = {**os.environ, "HOME": str(home), "PRODUCT_HARNESS_REPO_PATH": str(repo), "PRODUCT_HARNESS_LOCAL_CHECKOUT": "1"}
    result = subprocess.run([str(repo / "install.sh"), "latest"], check=True, env=env, text=True, capture_output=True)
    assert result.stdout.count("Commands:") == 1
    assert (home / ".local/bin/product-harness-update").is_symlink()
