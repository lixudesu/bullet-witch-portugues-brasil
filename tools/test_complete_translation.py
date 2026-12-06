"""Verifica realocação de strings e integridade das tags sem alterar originais."""
import struct
import unittest
from complete_translation import ROOT, refs, normalized, TAGS


class FormatTests(unittest.TestCase):
    def test_relocation(self):
        data = (ROOT / "arquivos/originais/data/text/BW6_0500.bin").read_bytes()
        stringbase, references = refs(data, 0)
        target, positions = next((o, ps) for o, ps in references.items() if data[o:].startswith(b"So, are you satisfied?\0"))
        replacement = "Uma tradução propositalmente maior que o original para testar os ponteiros.".encode("utf-8")
        output = bytearray(data)
        output.extend(replacement+b"\0")
        for at in positions:
            struct.pack_into("<I", output, at, len(data)-stringbase)
        newbase, updated = refs(output, 0)
        self.assertEqual(newbase, stringbase)
        self.assertEqual(updated[len(data)], positions)
        self.assertEqual(output[len(data):-1], replacement)
        allowed = {i for at in positions for i in range(at, at+4)}
        self.assertTrue(all(a == b or i in allowed for i, (a,b) in enumerate(zip(data,output))))

    def test_reflow_keeps_markup(self):
        source = "<col blue>Help<col end>\nA long\nwrapped sentence <kico atk>."
        result = normalized(source)
        self.assertIn("long wrapped sentence", result)
        self.assertEqual(TAGS.findall(source), TAGS.findall(result))


if __name__ == "__main__":
    unittest.main()
