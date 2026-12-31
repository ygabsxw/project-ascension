"""Limites do relatório. Dados artificiais, sem servidor e sem ler o pack."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import teste_geracao as teste


class Criterios(unittest.TestCase):
    def rodada(self, total=10, segundos=4.99, destino=True, **mudancas):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            dirs = []
            for i, seed in enumerate(teste.SEEDS):
                pasta = Path(tmp, str(seed))
                pasta.mkdir()
                dirs.append(pasta)
                grupos = [dict(chave=teste.USINA + "|a", sorteios=4 if i == 0 else total - 4)]
                buscas = [dict(origem=o, segundos=segundos, destino="x" if destino else None) for o in teste.ORIGENS]
                catalogo = dict(seed=seed, chunks=640000, grupos=grupos, casos=1, erros=[], semSorteio=[],
                                verificarUsina=True, locate=buscas)
                (pasta / "catalogo.json").write_text(json.dumps(catalogo), encoding="utf-8")
                raiz = teste.USINA + "_a"
                linha = dict(estrutura=teste.USINA, modelo=raiz, relevo="acidentado", desnivel=49, x=4, z=8,
                             pecas=[raiz] + ["anexo"] * (teste.PECAS["a"] - 1), falhas_usina=[],
                             baus=20, baus_proprios=10, baus_alcancaveis=10, portas=56, portas_proprias=28,
                             portas_alcancaveis=28, colunas_soterradas=20, colunas_base=92, colunas_brutas=112,
                             perto=dict(alteradas=5, colunas=100), longe=dict(alteradas=0, colunas=100),
                             borda_retangulo=dict(acima_de_2=5, colunas=100, max=6), borda_pecas=dict(max=10),
                             blocos_removidos=500, segundos=1)
                if i:
                    linha.update(mudancas)
                (pasta / "resultados.jsonl").write_text(json.dumps(linha), encoding="utf-8")
            with patch.object(teste, "esperado", side_effect=lambda p: (10, 56) if p == raiz else (0, 0)):
                return teste.avaliar_par(dirs)

    def test_limites_inclusivos_e_baus_de_outra_estrutura(self):
        self.assertEqual(self.rodada(), 0)

    def test_frequencia_conjunta(self):
        self.assertEqual(self.rodada(total=9), 1)

    def test_locate(self):
        self.assertEqual(self.rodada(segundos=5), 1)
        self.assertEqual(self.rodada(destino=False), 1)
        self.assertTrue(teste.validar_buscas({"locate": []}))

    def test_integridade_acesso_e_relevo(self):
        for mudanca in (dict(baus_proprios=9), dict(baus_alcancaveis=9), dict(portas_alcancaveis=27),
                        dict(colunas_soterradas=21), dict(falhas_usina=["porta substituída"]),
                        dict(perto=dict(alteradas=6, colunas=100)),
                        dict(borda_retangulo=dict(acima_de_2=6, colunas=100, max=8)),
                        dict(cruzamentos=["iceandfire:graveyard@200,1"])):
            with self.subTest(mudanca=mudanca):
                self.assertEqual(self.rodada(**mudanca), 1)


if __name__ == "__main__":
    unittest.main()
