"""Executar na raiz de um repositório limpo. Python 3.9+."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run
import shutil
import sys
import tempfile

ROOT = Path.cwd()
TASKS = {
    "peso": "Retorne o maior entre peso_real e peso_cubado.",
    "tarifa": "Multiplique os kg faturáveis pela tarifa em centavos por kg.",
    "pedagio": "Some a lista de pedágios em centavos. Lista vazia soma zero.",
    "diferenca": "Subtraia o valor previsto do cobrado, mantendo o sinal.",
    "situacao": "Retorne 'revisar' se o valor absoluto da diferença superar a tolerância, ou 'ok' caso contrário.",
}


def git(folder, *args):
    return run(["git", "-C", folder, *args], check=True, capture_output=True).stdout


def main():
    if not shutil.which("codex"):
        sys.exit("Instale e autentique o Codex CLI antes de iniciar.")
    if git(ROOT, "status", "--porcelain"):
        sys.exit("Registre o plano e as alterações em um commit antes de iniciar.")
    base = git(ROOT, "rev-parse", "HEAD").decode().strip()
    batch = Path(tempfile.mkdtemp(prefix="frete-"))
    print(f"Lote: {batch}\nBase: {base}", flush=True)

    # O Git prepara todas as árvores antes de iniciar processos concorrentes.
    for name in [*TASKS, "integracao"]:
        git(ROOT, "worktree", "add", "--detach", str(batch / name), base)

    def worker(name):
        folder = batch / name
        target = f"regras/{name}.py"
        prompt = (f"Edite apenas {target}. Preserve a assinatura. {TASKS[name]} "
                  "Use inteiros. Não faça commit. Rode o teste desta regra com "
                  f"python3 -m unittest test_frete.TestFrete.test_{name}.")
        with (batch / f"{name}.log").open("w") as log:
            result = run(["codex", "exec", "--sandbox", "workspace-write", prompt],
                         cwd=folder, stdout=log, stderr=log)
        if result.returncode:
            raise RuntimeError(f"Worker {name} falhou. Consulte {batch}/{name}.log")
        tracked = git(folder, "diff", "--name-only", base).decode().splitlines()
        extra = git(folder, "ls-files", "--others", "--exclude-standard")
        if tracked != [target] or extra:
            raise RuntimeError(f"Entrega ausente ou fora de escopo: {name}")
        run([sys.executable, "-m", "unittest", f"test_frete.TestFrete.test_{name}"],
            cwd=folder, check=True)
        patch = batch / f"{name}.patch"
        patch.write_bytes(git(folder, "diff", "--binary", base, "--", target))
        return patch

    with ThreadPoolExecutor(max_workers=len(TASKS)) as pool:
        patches = list(pool.map(worker, TASKS))
    integration = batch / "integracao"
    for patch in patches:
        git(integration, "apply", str(patch))
    run([sys.executable, "-m", "unittest", "-v"], cwd=integration, check=True)
    combined = batch / "revisao.patch"
    combined.write_bytes(git(integration, "diff", "--binary", base))
    print(f"Testes passaram. Revise {combined} antes de integrar.")


if __name__ == "__main__":
    main()
