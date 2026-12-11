"""Executa a suíte e gera evidências reais, sem alterar o motor."""
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
import json
import platform
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True)
    if r.returncode:
        raise SystemExit(r.stderr or "Git indisponível")
    return r.stdout.strip()


def main():
    base = git("rev-parse", "HEAD")
    alteracoes = git("status", "--porcelain")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT,
                       text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(r.stdout, end="")
    if r.returncode:
        raise SystemExit("Suíte não aprovada; nenhuma evidência nova foi gravada.")
    from calculo import integracao, validacao, paraboloide
    casos = [("cubo", "cartesiano", {"lado":2}),
             ("esfera", "cartesiano", {"raio":2}),
             ("esfera", "esferico", {"raio":2}),
             ("cilindro", "cartesiano", {"raio":2,"altura":3}),
             ("cilindro", "cilindrico", {"raio":2,"altura":3}),
             ("cone", "cartesiano", {"raio":2,"altura":3}),
             ("cone", "cilindrico", {"raio":2,"altura":3})]
    linhas = []
    for solido, sistema, dimensoes in casos:
        for n in (10,20,40):
            for modelo, rho, a in (("constante",1,0), ("linear",1000,0.8)):
                p = dict(solido=solido, densidade=rho, resolucao=n, **dimensoes)
                if modelo == "linear":
                    p.update(modelo_densidade=modelo, a=a)
                q = (integracao.integrar_cartesiano(**p) if sistema == "cartesiano" else
                     integracao.integrar_curvilineo(sistema=sistema, **p))
                linhas.append(dict(sistema=sistema, parametros=q["parametros"],
                                   grandezas=q["grandezas"], validacao=validacao.validar_resultado(q),
                                   estatisticas=q["estatisticas"]))
    dupla_tripla = []
    for n in (10,20,40):
        q = paraboloide.integrar_paraboloide(2,4,n)
        dupla_tripla.append({k:v for k,v in q.items() if k != "grade"})
    match = re.search(r"(\d+) passed", r.stdout)
    registro = dict(data_utc=datetime.now(timezone.utc).isoformat(), commit_base=base,
                    arvore_limpa_antes=not bool(alteracoes), python=platform.python_version(),
                    sistema=platform.system(), arquitetura=platform.machine(),
                    dependencias={k:version(k) for k in ("numpy","streamlit","plotly","pytest")},
                    testes_aprovados=int(match.group(1)) if match else None,
                    testes_saida_codigo=r.returncode, casos=linhas, paraboloide=dupla_tripla)
    dados = json.dumps(registro, ensure_ascii=False, indent=2, allow_nan=False)+"\n"
    pasta = ROOT / "docs/evidencias"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta/"testes.txt").write_text(r.stdout, encoding="utf-8")
    (pasta/"resultados.json").write_text(dados, encoding="utf-8")
    print("Evidências registradas em docs/evidencias/.")


if __name__ == "__main__":
    main()
