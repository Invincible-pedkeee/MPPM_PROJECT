# MPPM • FTN_49 • PR52/2023
Radi jednu fazu po zahtjevu. Objasni korisniku tok zahtjeva od rute do servisa i daj mu kratku vježbu za odbranu. Zadrži postojeće API ugovore i strukturu. Ne mijenjaj profiles/FTN_49_PR52_2023.xml. Testove izoluj od lokalnog storage direktorijuma. Prije i poslije rada pokreni .venv/Scripts/python.exe -m pytest -q na Windowsu. Prijavi stvarne rezultate. Ne šalji na GitHub bez dogovora.

## Naredna faza 5
Pregledaj api/routes/data_routes.py, application/services/data_service.py, store i conformance. Prvo testovi, zatim uvoz CIMXML, Turtle i N-Triples i izvoz u ta tri formata plus TriG i N-Quads. Provjeri očuvanje RDF grafa nakon ponovnog čitanja, greške formata, očuvanje stanja nakon neuspjelog uvoza, invalidaciju keša i čuvanje na disk. Objasni kako se obrađuju imenovani grafovi. Ne mijenjaj ostale servise bez potrebe.

## Dalji redoslijed
6 GDA. 7 SPARQL, TYPE_COUNTS, DUPLICATE_NAMES, CHILDREN_COUNTS, keš i paginacija. 8 CIMXML sa najmanje četiri povezane instance svake od pet konkretnih klasa. 9 SHACL po konkretnoj klasi. 10 Model razlika, izmjena, dodavanje, brisanje, neispravan primjer, istorija i undo. 11 GUI za sve rute. 12 Interaktivni graf stanja mreže. 13 Integracioni testovi. 14 PyInstaller mppm.exe. 15 Odbrana i samostalne vježbe SPARQL i SHACL.
