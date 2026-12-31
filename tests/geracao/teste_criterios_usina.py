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
    def rodada(self, total=10, segundos=4.99, destino=True, externa=False, diferencas=(), **mudancas):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            dirs = []
            for i, seed in enumerate(teste.SEEDS):
                pasta = Path(tmp, str(seed))
                pasta.mkdir()
                dirs.append(pasta)
                grupos = [dict(chave=teste.USINA + "|a", sorteios=4 if i == 0 else total - 4)]
                buscas = [dict(origem=o, segundos=segundos, destino="x" if destino else None) for o in teste.ORIGENS]
                catalogo = dict(seed=seed, chunks=640000, grupos=grupos, casos=1, erros=[], semSorteio=[],
                                verificarUsina=True, locate=buscas,
                                referenciasUsina={"2840, -9528": "sem início na sondagem"} if not i else {})
                if diferencas is not None:
                    catalogo["sorteio_diferencas"] = list(diferencas)
                if externa and not i:
                    catalogo["referenciasUsina"]["4, 8"] = "usina A"
                (pasta / "catalogo.json").write_text(json.dumps(catalogo), encoding="utf-8")
                raiz = teste.USINA + "_a"
                linha = dict(estrutura=teste.USINA, modelo=raiz, relevo="acidentado", desnivel=49, x=4, z=8,
                             pecas=[raiz] + ["anexo"] * (teste.PECAS["a"] - 1), falhas_usina=[],
                             metrica_antiga=dict(baus=20, baus_alcancaveis=9, portas_alcancaveis=27,
                                                 colunas_soterradas=242),
                             baus=20, baus_proprios=10, baus_alcancaveis=10, portas=56, portas_proprias=28,
                             portas_alcancaveis=28, colunas_soterradas=20, colunas_base=92, colunas_brutas=112,
                             perto=dict(alteradas=5, colunas=100), longe=dict(alteradas=0, colunas=100),
                             borda_retangulo=dict(acima_de_2=5, colunas=100, max=6), borda_pecas=dict(max=10),
                             blocos_removidos=500, blocos_molde=30000, blocos_perdidos=22000,
                             blocos_visiveis_perdidos=100, segundos=1)
                if i:
                    linha.update(mudancas)
                (pasta / "resultados.jsonl").write_text(json.dumps(linha), encoding="utf-8")
            with patch.object(teste, "esperado", side_effect=lambda p: (10, 56) if p == raiz else (0, 0)):
                codigo = teste.avaliar_par(dirs)
                self.assertIn("(2840, -9528) sem início na sondagem",
                              (dirs[0] / "RELATORIO.md").read_text(encoding="utf-8"))
                self.relatorio = (dirs[1] / "RELATORIO.md").read_text(encoding="utf-8")
                return codigo

    def test_limites_inclusivos_e_baus_de_outra_estrutura(self):
        self.assertEqual(self.rodada(), 0)

    def test_mesmos_chunks_com_as_duas_metricas(self):
        self.assertEqual(self.rodada(), 0)
        self.assertIn("| A | 4, 8 | 9/20 → 10/10 | 27 → 28/28 | 242 → 20 |", self.relatorio)
        self.assertEqual(self.rodada(metrica_antiga=dict(baus=10, baus_alcancaveis=10,
                                                        portas_alcancaveis=28), colunas_soterradas=21), 1)
        self.assertIn("— → 21", self.relatorio)

    def test_referencia_externa_nao_substitui_amostra_de_terra(self):
        self.assertEqual(self.rodada(externa=True), 2)

    def test_blocos_do_molde(self):
        self.assertEqual(self.rodada(blocos_visiveis_perdidos=101,
                                     blocos_perdidos_tipos={"minecraft:iron_block -> minecraft:air": 101}), 1)
        self.assertIn("101 blocos visíveis do molde perdidos", self.relatorio)
        self.assertIn("minecraft:iron_block -> minecraft:air: 101", self.relatorio)

    def test_sorteio_em_serie_e_repetivel(self):
        self.assertEqual(self.rodada(diferencas=None), 2)
        self.assertEqual(self.rodada(diferencas=["ascension:abandoned_nuclear_plant [1, 2]"]), 1)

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
