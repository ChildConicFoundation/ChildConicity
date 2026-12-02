"""Download-shaped corpus tree used to check that normalization keeps every transcript.

Each supported corpus appears with the layout that its normalizer actually walks,
plus a few traps that used to hide silent drops (Providence ``Phon/``, Bates files
outside a session folder, NewEngland ``00more/``, HSLLD name clashes).
"""

from __future__ import annotations

from pathlib import Path

# Files whose name does not identify one child. The normalizer leaves them out on
# purpose; the count test must list them here so a silent drop elsewhere still fails.
HSLLD_EXCLUDED_RELATIVE_PATHS = frozenset(
    {
        "HV1/BR/bob2br1.cha",
        "HV1/BR/cal_jakbr1.cha",
        "HV1/BR/zan_alibr1_mi1.cha",
        "HV1/ER/cal_jaker1.cha",
        "HV1/TP/cal_jaktp1.cha",
        "HV2/BR/con_joeact2.cha",
        "HV2/BR/remmi2br2er2.cha",
        "HV2/MT/jeamt.cha",
    }
)


def _cha(corpus_name, speaker="CHI", age="1;06.02", role="Target_Child"):
    return (
        "@UTF8\n"
        "@Begin\n"
        "@Languages:\teng\n"
        f"@ID:\teng|{corpus_name}|{speaker}|{age}|female|||{role}|||\n"
        f"*{speaker}:\thello .\n"
        "@End\n"
    )


def _par_only(corpus_name):
    return (
        "@UTF8\n"
        "@Begin\n"
        "@Languages:\teng\n"
        f"@ID:\teng|{corpus_name}|PAR0|||||Participant|||\n"
        f"@ID:\teng|{corpus_name}|PAR1|||||Participant|||\n"
        "*PAR0:\thello .\n"
        "@End\n"
    )


def _hslld_target(age="3;07.08"):
    return (
        "@UTF8\n"
        "@Begin\n"
        "@Languages:\teng\n"
        f"@ID:\teng|HSLLD|CHI|{age}|male|||Target_Child|||\n"
        "*CHI:\thello .\n"
        "@End\n"
    )


# Nested dict: directories are dicts, files are strings (file contents).
NORMALIZATION_TREE = {
    "ACAD": {
        # Child-id folders, same layout as the download (1/, 55/, ...).
        "1": {
            "1_3Y_2M_R1.cha": _cha("ACAD", age="3;02."),
        },
        "55": {
            "55_4Y_3M_R2.cha": _cha("ACAD", age="4;03."),
            "55_4Y_7M_R25.cha": _cha("ACAD", age="4;07."),
            "55_4Y_7M_R32b.cha": _cha("ACAD", age="4;07."),
        },
        "0metadata.cdc": "not a transcript\n",
    },
    "Bates": {
        # Session folders are the real input; a root-level .cha must stay out.
        "Free20": {
            "amy.cha": _cha("Bates", age="1;08.00"),
            "rick.cha": _cha("Bates", age="1;08.00"),
        },
        "Snack28": {
            "amy28.cha": _cha("Bates", age="2;04.00"),
        },
        "orphan.cha": _cha("Bates", age="9;99.99"),
    },
    "Bernstein": {
        # Children play sessions and maternal interviews flatten into one child folder.
        "Children": {
            "Marie": {
                "010600.cha": _cha("Bernstein", age="1;06."),
                "010800.cha": _cha("Bernstein", age="1;08."),
            },
            "Amelia": {
                # Mother-only transcript: keep it, leave it without age.
                "011000.cha": _par_only("Bernstein"),
            },
        },
        "Interview": {
            "Marie": {
                "marie1.cha": _cha("Bernstein", age="1;05."),
                "marie2.cha": _cha("Bernstein", age="1;08."),
            },
            "Amelia": {
                "amelia1.cha": _par_only("Bernstein"),
            },
        },
        "0metadata.cdc": "not a transcript\n",
    },
    "Bliss": {
        # Flat download: one .cha per child, named by the child stem.
        "noraimee.cha": _cha("Bliss", age="5;04."),
        "norjusti.cha": _cha("Bliss", age="4;06."),
        "0types.txt": "not a transcript\n",
    },
    "Bloom": {
        "Peter": {
            "010908.cha": _cha("Bloom", age="1;09.08"),
            "020415.cha": _cha("Bloom", age="2;04.15"),
        },
        "Gia": {
            "011200.cha": _cha("Bloom", age="1;12.00"),
        },
    },
    "Bohannon": {
        "Bax": {
            "russ.cha": _cha("Bohannon", age="3;00."),
            "mich.cha": _cha("Bohannon", age="3;00."),
        },
        "Nat": {
            "fran.cha": _cha("Bohannon", age="2;08."),
        },
    },
    "Braunwald": {
        # One child (Laura): root sessions plus 0diary entries that reuse names.
        "010510.cha": _cha("Braunwald", age="1;05.10"),
        "020308a.cha": _par_only("Braunwald"),
        "0diary": {
            "010510.cha": _cha("Braunwald", age="01;05.10"),
            "010301.cha": _cha("Braunwald", age="01;03.01"),
        },
        "0metadata.cdc": "not a transcript\n",
    },
    "CAPIL": {
        "child": {
            "21-66F_Artist.cha": (
                "@UTF8\n@Begin\n@Languages:\teng\n"
                "@Participants:\tSPK Speaker\n"
                "@ID:\teng|CAPIL|SPK|5;06.|female||Multiple|Speaker|||\n"
                "*SPK:\thello .\n@End\n"
            ),
            "21-66F_School.cha": (
                "@UTF8\n@Begin\n@Languages:\teng\n"
                "@Participants:\tSPK Speaker\n"
                "@ID:\teng|CAPIL|SPK|5;06.|female||Multiple|Speaker|||\n"
                "*SPK:\tschool .\n@End\n"
            ),
        },
        "adult": {
            "21-19F_Expos.cha": (
                "@UTF8\n@Begin\n@Languages:\teng\n"
                "@Participants:\tSPK Speaker\n"
                "@ID:\teng|CAPIL|SPK|19;00.|female||Multiple|Speaker|||\n"
                "*SPK:\tadult .\n@End\n"
            ),
        },
        "0metadata.cdc": "not a transcript\n",
    },
    "Champaign": {
        # Age folders (months + context). Child id is the file stem.
        "21P": {
            "57B.cha": _cha("Champaign", age="1;09."),
            "08G.cha": _cha("Champaign", age=""),
        },
        "21X": {
            "57B.cha": _cha("Champaign", age="1;09."),
            "08G.cha": _cha("Champaign", age=""),
        },
        "24P": {
            "57B.cha": _cha("Champaign", age="2;00."),
        },
    },
    "Clark": {
        "020223.cha": _cha("Clark", age="2;02.23"),
        "020815a.cha": _cha("Clark", age="2;08.15"),
        "0types.txt": "not a transcript\n",
    },
    "ComptonPater": {
        "CHAT": {
            "Trevor": {
                "020504.cha": _cha("ComptonPater", age="2;05.04"),
                "020412.cha": _cha("ComptonPater", age="2;04.12"),
            },
            "Julia": {
                "010104.cha": _cha("ComptonPater", age="1;01.04"),
            },
        },
        "Phon": {
            "Trevor": {
                "decoy.cha": _cha("ComptonPater", age="9;99.99"),
            },
        },
    },
    "Davis": {
        "CHAT": {
            "Anthony": {
                "011118.cha": _cha("Davis", age="1;11.18"),
                "011101.cha": _cha("Davis", age="1;11.01"),
            },
        },
        "Phon": {
            "Anthony": {
                "decoy.cha": _cha("Davis", age="9;99.99"),
            },
        },
    },
    "Davis-CDI": {
        "CHAT": {
            "Cha": {
                "WG": {
                    "1_03_01.cha": _cha("Davis-CDI", age="1;03.01"),
                },
                "WS": {
                    "1_00_27.cha": _cha("Davis-CDI", age="1;00.27"),
                },
            },
            "Nat": {
                "WG": {
                    "1_02_12.cha": _cha("Davis-CDI", age="1;02.12"),
                },
            },
        },
        "Phon": {
            "Cha": {
                "decoy.cha": _cha("Davis-CDI", age="9;99.99"),
            },
        },
    },
    "Demetras1": {
        "020029.cha": _cha("Demetras1", age="2;00.29"),
        "021004.cha": _cha("Demetras1", age="2;10.04"),
        "0types.txt": "not a transcript\n",
    },
    "Demetras2": {
        "Jimmy": {
            "father": {
                "020212.cha": _cha("Demetras2", age="2;02.12"),
            },
            "mother": {
                "020212.cha": _cha("Demetras2", age=""),
            },
        },
        "Tim": {
            "father": {
                "020130.cha": _cha("Demetras2", age="2;01.30"),
            },
        },
    },
    "EHS": {
        "14-mot": {
            "1456.cha": _cha("EHS", age="1;02."),
            "0758.cha": _cha("EHS", age=""),
        },
        "24-mot": {
            "1456.cha": _cha("EHS", age="1;11.22"),
        },
        "pre-K-mot": {
            "1456.cha": _cha("EHS", age="4;06."),
        },
        "nice-mean": {
            "1456.cha": _cha("EHS", age=""),
        },
    },
    "Evans": {
        "dyad01.cha": _cha("Evans", age="6;07.17"),
        "dyad02.cha": _cha("Evans", age="5;11.09"),
        "0types.txt": "not a transcript\n",
    },
    "Feldman": {
        "010201.cha": _cha("Feldman", age="1;02.01"),
        "020412.cha": _par_only("Feldman"),
        "0types.txt": "not a transcript\n",
    },
    "Garvey": {
        "amyann.cha": _cha("Garvey", age="5;02."),
        "kengay.cha": _cha("Garvey", age="5;02."),
        "0types.txt": "not a transcript\n",
    },
    "Gathercole": {
        "01.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Gathercole|ERN|2;10.|female|||Target_Child|||\n"
            "@ID:\teng|Gathercole|JEF|2;09.|male|||Target_Child|||\n"
        ),
        "02.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Gathercole|LUK|2;11.|male|||Target_Child|||\n"
        ),
        "0types.txt": "not a transcript\n",
    },
    "Gelman": {
        "1998-Books": {
            "picturebook35": {
                "03.cha": _cha("Gelman", age="3;00.24"),
            },
        },
        "2004-Gender": {
            "03.cha": _cha("Gelman", age="2;10.07"),
        },
        "2016-Robodog": {
            "12.cha": _cha("Gelman", age="5;06."),
        },
        "0metadata.cdc": "not a transcript\n",
    },
    "Gleason": {
        "Father": {
            "andy.cha": _cha("Gleason", age="2;01."),
            "william.cha": _par_only("Gleason"),
        },
        "Dinner": {
            "andy.cha": _cha("Gleason", age="2;01."),
        },
        "Mother": {
            "andy.cha": _cha("Gleason", age="2;01."),
        },
        "0metadata.cdc": "not a transcript\n",
    },
    "Goad": {
        "CHAT": {
            "Julia": {
                "11024.cha": _cha("Goad", age="1;10.24"),
            },
            "Sonya": {
                "10913.cha": _cha("Goad", age="1;09.13"),
            },
        },
        "Phon": {
            "Julia": {
                "decoy.cha": _cha("Goad", age="9;99.99"),
            },
        },
    },
    "Haggerty": {
        "haggerty.cha": _cha("Haggerty", age="2;07.18"),
        "0metadata.cdc": "not a transcript\n",
    },
    "Hall": {
        "BlackPro": {
            "anc.cha": _par_only("Hall"),
        },
        "WhiteWork": {
            "boo.cha": _par_only("Hall"),
        },
        "0metadata.cdc": "not a transcript\n",
    },
    "Higginson": {
        "April": {
            "april01.cha": _cha("Higginson", age="1;07."),
        },
        "June": {
            "june05.cha": _cha("Higginson", age="1;05."),
            "june14.cha": _cha("Higginson", age="1;09."),
        },
        "May": {
            "may01.cha": _cha("Higginson", age="0;11."),
        },
        "0types.txt": "not a transcript\n",
    },
    "Inkelas": {
        "CHAT": {
            "E": {
                "000608.cha": _cha("Inkelas", age="0;06.08"),
                "000709.cha": _cha("Inkelas", age="0;07.09"),
            },
        },
        "Phon": {
            "E": {
                "decoy.cha": _cha("Inkelas", age="9;99.99"),
            },
        },
    },
    "MacWhinney": {
        "010411a.cha": _cha("MacWhinney", age="1;04.11"),
        "010603c.cha": _par_only("MacWhinney"),
        "0young-ASR": {
            "000203a.cha": _par_only("MacWhinney"),
        },
        "0older-ASR": {
            "070809a.cha": _par_only("MacWhinney"),
        },
        "0types.txt": "not a transcript\n",
    },
    "McCune": {
        "Alice": {
            "010428.cha": _cha("McCune", age="1;04.28"),
            "000908.cha": _par_only("McCune"),
        },
        "Rick": {
            "020000.cha": _cha("McCune", age="2;00."),
        },
        "0types.txt": "not a transcript\n",
    },
    "McMillan": {
        "rachel.cha": _cha("McMillan", age="2;04."),
        "sarah.cha": _cha("McMillan", age="2;04."),
        "triplets.cha": _cha("McMillan", age="2;02."),
        "0types.txt": "not a transcript\n",
    },
    "Menn": {
        "CHAT": {
            "010015.cha": _cha("Menn", age="1;00.15"),
            "010113.cha": _cha("Menn", age="1;01.13"),
        },
        "Phon": {
            "Menn": {
                "decoy.cha": _cha("Menn", age="9;99.99"),
            },
        },
    },
    "Morisset": {
        "Seattle": {
            "702m30.cha": _cha("Morisset", age="2;06."),
        },
        "Topeka": {
            "101m30t.cha": _cha("Morisset", age="2;06."),
        },
        "UCLA": {
            "101m36.cha": _cha("Morisset", age="3;00."),
        },
        "0types.txt": "not a transcript\n",
    },
    "Nelson": {
        "010719.cha": _cha("Nelson", age="1;07.19"),
        "011018.cha": _par_only("Nelson"),
        "0types.txt": "not a transcript\n",
    },
    "NewmanRatner": {
        "07": {
            "4269LP.cha": _par_only("NewmanRatner"),
            "4619WZ.cha": _cha("NewmanRatner", age="0;07."),
        },
        "Interviews": {
            "07": {
                "4269LP.cha": _par_only("NewmanRatner"),
            },
        },
        "0types.txt": "not a transcript\n",
    },
    "Nicolopoulou": {
        "MP93": {
            "MP93_01kai_2.cha": _cha("Nicolopoulou", age="3;04.12"),
        },
        "MP94": {
            "MP94_22Kai_2.cha": _cha("Nicolopoulou", age="4;01."),
        },
        "MP99": {
            "MP99_33myrtle.cha": _cha("Nicolopoulou", age="5;00."),
        },
        "0types.txt": "not a transcript\n",
    },
    "Nippold": {
        "AF.cha": _cha("Nippold", age="13;01."),
        "ZM.cha": _cha("Nippold", age="14;02."),
        "0types.txt": "not a transcript\n",
    },
    "OCSC": {
        "4": {
            "4001.cha": _cha("OCSC", age="4;01.27"),
        },
        "5": {
            "5001.cha": _cha("OCSC", age="5;00."),
        },
        "0types.txt": "not a transcript\n",
    },
    "PaidoEnglish": {
        "CHAT": {
            "2a": {
                "e2at01f321.cha": _cha("PaidoEnglish", age="2;03."),
            },
            "3a": {
                "e3at01f211.cha": _cha("PaidoEnglish", age="3;00."),
            },
        },
        "Phon": {
            "2a": {
                "decoy.cha": _cha("PaidoEnglish", age="9;99.99"),
            },
        },
    },
    "Penney": {
        "CHAT": {
            "Narrative": {
                "D05.cha": _cha("Penney", age="6;01.05"),
            },
            "PictureNaming": {
                "D05.cha": _cha("Penney", age="6;01.05"),
            },
        },
        "Phon": {
            "Narrative": {
                "decoy.cha": _cha("Penney", age="9;99.99"),
            },
        },
    },
    "Peters": {
        "010327a.cha": _cha("Peters", age="1;03.27"),
        "020103a.cha": _par_only("Peters"),
        "0types.txt": "not a transcript\n",
    },
    "Rollins": {
        "af06.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Rollins|MOT|||||Mother|||\n"
        ),
        "af12.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Rollins|CHI|||||Target_Child|||\n"
        ),
        "jw12a.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Rollins|MOT|||||Mother|||\n"
        ),
        "jw12b.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Rollins|MOT|||||Mother|||\n"
        ),
        "0types.txt": "not a transcript\n",
    },
    "Rowe": {
        "10": {
            "112.cha": (
                "@Languages:\teng\n"
                "@ID:\teng|Rowe|CHI||female|||Child|||\n"
            ),
        },
        "12": {
            "112.cha": (
                "@Languages:\teng\n"
                "@ID:\teng|Rowe|CHI||female|||Child|||\n"
            ),
        },
        "0types.txt": "not a transcript\n",
    },
    "Sawyer": {
        "1-14-92.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Sawyer|A|||||Child|||\n"
            "@ID:\teng|Sawyer|JW|||||Child|||\n"
        ),
        "1-15-92.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Sawyer|MU|||||Child|||\n"
        ),
        "0types.txt": "not a transcript\n",
    },
    "Snow": {
        "020518a.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Snow|CHI|2;05.18|male|TD||Target_Child|||\n"
        ),
        "021100c.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Snow|PAR0|||||Participant|||\n"
        ),
        "0types.txt": "not a transcript\n",
    },
    "Soderstrom": {
        "Joe": {
            "000530.cha": (
                "@Languages:\teng\n"
                "@ID:\teng|Soderstrom|CHI|0;05.30|male|||Target_Child|||\n"
            ),
        },
        "The": {
            "000615a.cha": (
                "@Languages:\teng\n"
                "@ID:\teng|Soderstrom|CHI|0;06.15|female|||Target_Child|||\n"
            ),
        },
        "0types.txt": "not a transcript\n",
    },
    "Sprott": {
        "01Goldilocks.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Sprott|SI|3;05.||||Child|||\n"
            "@ID:\teng|Sprott|JE|3;11.||||Child|||\n"
        ),
        "02MarblePlay.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Sprott|TP|2;10.||||Child|||\n"
        ),
        "0types.txt": "not a transcript\n",
    },
    "StanfordEnglish": {
        "CHAT": {
            "deb": {
                "deb00.cha": (
                    "@Languages:\teng\n"
                    "@ID:\teng|StanfordEnglish|CHI|0;09.17|female|||Target_Child|||\n"
                ),
            },
            "emi": {
                "emi00.cha": (
                    "@Languages:\teng\n"
                    "@ID:\teng|StanfordEnglish|CHI|0;10.00|female|||Target_Child|||\n"
                ),
            },
        },
        "Phon": {
            "deb": {
                "decoy.cha": (
                    "@Languages:\teng\n"
                    "@ID:\teng|StanfordEnglish|CHI|9;99.99|female|||Target_Child|||\n"
                ),
            },
        },
        "0types.txt": "not a transcript\n",
    },
    "StoopsMontag": {
        "11020": {
            "New": {
                "01_Idea.cha": (
                    "@Languages:\teng\n"
                    "@ID:\teng|StoopsMontag|CHI|||||Target_Child|||\n"
                ),
            },
            "Owned": {
                "01_Idea.cha": (
                    "@Languages:\teng\n"
                    "@ID:\teng|StoopsMontag|CHI|||||Target_Child|||\n"
                ),
            },
        },
        "0types.txt": "not a transcript\n",
    },
    "Suppes": {
        "011116.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Suppes|CHI|1;11.16|female|TD||Target_Child|||\n"
        ),
        "011124.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Suppes|CHI|1;11.24|female|TD||Target_Child|||\n"
        ),
        "0types.txt": "not a transcript\n",
    },
    "Tardif": {
        "e01.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Tardif|CHI|1;08.02|female|TD||Target_Child|||\n"
        ),
        "e02.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Tardif|CHI|1;07.14|male|TD||Target_Child|||\n"
        ),
        "0types.txt": "not a transcript\n",
    },
    "Valian": {
        "01a.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Valian|CHI|2;01.03|female|TD||Target_Child|||\n"
        ),
        "01b.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Valian|CHI|2;01.12|female|TD||Target_Child|||\n"
        ),
        "0types.txt": "not a transcript\n",
    },
    "VanHouten": {
        "Twos": {
            "freeplay": {
                "huntf.cha": (
                    "@Languages:\teng\n"
                    "@ID:\teng|VanHouten|CHI|2;06.00|female|||Target_Child|||\n"
                ),
            },
        },
        "Threes": {
            "teaching": {
                "huntt.cha": (
                    "@Languages:\teng\n"
                    "@ID:\teng|VanHouten|CHI|3;05.00|female|||Target_Child|||\n"
                ),
            },
        },
        "0types.txt": "not a transcript\n",
    },
    "Warren": {
        "alfred.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Warren|CHI|2;06.|male|TD||Target_Child|||\n"
        ),
        "allen.cha": (
            "@Languages:\teng\n"
            "@ID:\teng|Warren|CHI|2;03.|male|TD||Target_Child|||\n"
        ),
        "0types.txt": "not a transcript\n",
    },
    "Weist": {
        "Ben": {
            "020406.cha": (
                "@Languages:\teng\n"
                "@ID:\teng|Weist|CHI|2;04.06||||Target_Child|||\n"
            ),
        },
        "Jillian": {
            "020101.cha": (
                "@Languages:\teng\n"
                "@ID:\teng|Weist|CHI|2;01.01||||Target_Child|||\n"
            ),
        },
        "0types.txt": "not a transcript\n",
    },
    "Brent": {
        "c1": {
            "010008.cha": _cha("Brent", age="1;00.08"),
            "001107.cha": _cha("Brent", age="0;11.07"),
        },
        "w3": {
            "000923.cha": _cha("Brent", age="0;09.23"),
        },
    },
    "Brown": {
        "Adam": {
            "020412.cha": _cha("Brown", age="2;04.12"),
        },
        "Eve": {
            "010600.cha": _cha("Brown", age="1;06.00"),
            "010700.cha": _cha("Brown", age="1;07.00"),
        },
        "Sarah": {
            "020300.cha": _cha("Brown", age="2;03.00"),
        },
    },
    "HSLLD": {
        "HV1": {
            "BR": {
                "jambr1.cha": _hslld_target("3;07.08"),
                # No CHI speaker, but the file name identifies the child: keep it.
                "anaact1.cha": _par_only("HSLLD"),
                # Name does not identify one child: listed in HSLLD_EXCLUDED_RELATIVE_PATHS.
                "cal_jakbr1.cha": _par_only("HSLLD"),
            },
            "MT": {
                "jammt1.cha": _hslld_target("3;07.09"),
            },
        },
        "HV2": {
            "TP": {
                "jestp2.cha": _hslld_target("4;04.29") + "*CHI:\tfirst .\n",
                # Same file name as a BR session: both must survive.
                "bratp2.cha": _par_only("HSLLD"),
            },
            "BR": {
                "bratp2.cha": _hslld_target("4;01.00"),
            },
        },
        "HV3": {
            "TP": {
                "jestp2.cha": _hslld_target("4;04.29") + "*CHI:\tsecond .\n",
            },
        },
    },
    "Kuczaj": {
        "030029.cha": _cha("Kuczaj", age="3;00.29"),
        "030524.cha": _cha("Kuczaj", age="3;05.24"),
        "notes.txt": "not a transcript\n",
    },
    "NewEngland": {
        "14": {
            "07.cha": _cha("NewEngland", age="1;02.05"),
            "02.cha": _cha("NewEngland", age="1;02.00"),
            "00more": {
                "07.cha": _cha("NewEngland", age=""),
                # No CHI speaker: still belongs to Target02, like the main folders.
                "02a.cha": _par_only("NewEngland"),
                "100.cha": _cha("NewEngland", age=""),
            },
        },
        "32": {
            # Age without an explicit day, same form the other corpora already read.
            "19.cha": _cha("NewEngland", age="2;08."),
        },
        "60": {
            "01.cha": _cha("NewEngland", age="5;00.00"),
        },
    },
    "Post": {
        "Lew": {
            "011121.cha": _cha("Post", age="1;11.21"),
        },
        "Tow": {
            "010705.cha": _cha("Post", age="1;07.05"),
            "010909.cha": _cha("Post", age="1;09.09"),
        },
    },
    "Providence": {
        "CHAT": {
            "Ethan": {
                "010700.cha": _cha("Providence", age="1;07.00"),
                "020100.cha": _cha(
                    "Providence", age="2;01.00"
                ).replace(
                    "@ID:\teng|Providence|",
                    "@ID:\teng, spa|Providence|",
                ),
            },
            "Lily": {
                "011107.cha": _cha("Providence", age="1;11.07"),
            },
        },
        # Phon looks like a child tree but must not be treated as input.
        "Phon": {
            "Ethan": {
                "decoy.cha": _cha("Providence", age="9;99.99"),
            },
        },
    },
    "Sachs": {
        "020521.cha": _cha("Sachs", age="2;05.21"),
        "011014.cha": _cha("Sachs", age="1;10.14"),
    },
    "VanKleeck": {
        "amy1.cha": _cha("VanKleeck", age="3;09."),
        "amy2.cha": _cha("VanKleeck", age="3;10."),
        "bree1.cha": _cha("VanKleeck", age="4;01."),
    },
}


def write_normalization_tree(root: Path) -> Path:
    """Materializes :data:`NORMALIZATION_TREE` under ``root`` and returns ``root``."""
    root = Path(root)
    _write_node(root, NORMALIZATION_TREE)
    return root


def _write_node(path: Path, node):
    if isinstance(node, dict):
        path.mkdir(parents=True, exist_ok=True)
        for name, child in node.items():
            _write_node(path / name, child)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(node, encoding="utf-8")


def count_cha_files(root: Path) -> int:
    root = Path(root)
    if not root.exists():
        return 0
    return sum(1 for path in root.rglob("*.cha") if path.is_file())


def expected_source_transcripts(corpus_name: str, source_dir: Path) -> list[Path]:
    """``.cha`` files this corpus must keep. Traps and exclusions are intentional."""
    source_dir = Path(source_dir)

    if corpus_name in {
        "ComptonPater",
        "Davis",
        "Davis-CDI",
        "Goad",
        "Inkelas",
        "Menn",
        "PaidoEnglish",
        "Penney",
        "Providence",
        "StanfordEnglish",
    }:
        return sorted((source_dir / "CHAT").rglob("*.cha"))

    if corpus_name == "Bernstein":
        transcripts = []
        for section in ("Children", "Interview"):
            section_dir = source_dir / section
            if section_dir.is_dir():
                transcripts.extend(sorted(section_dir.rglob("*.cha")))
        return transcripts

    if corpus_name == "CAPIL":
        transcripts = []
        for section in ("child", "adult"):
            section_dir = source_dir / section
            if section_dir.is_dir():
                transcripts.extend(sorted(section_dir.rglob("*.cha")))
        return transcripts

    if corpus_name == "Bates":
        transcripts = []
        for session_dir in sorted(source_dir.iterdir()):
            if session_dir.is_dir():
                transcripts.extend(sorted(session_dir.glob("*.cha")))
        return transcripts

    if corpus_name == "HSLLD":
        transcripts = []
        for path in sorted(source_dir.rglob("*.cha")):
            relative = path.relative_to(source_dir).as_posix()
            if relative not in HSLLD_EXCLUDED_RELATIVE_PATHS:
                transcripts.append(path)
        return transcripts

    if corpus_name in {
        "Bliss",
        "Clark",
        "Demetras1",
        "Evans",
        "Feldman",
        "Garvey",
        "Gathercole",
        "Haggerty",
        "Kuczaj",
        "McMillan",
        "Nelson",
        "Nippold",
        "Peters",
        "Rollins",
        "Sachs",
        "VanKleeck",
    }:
        return sorted(path for path in source_dir.glob("*.cha") if path.is_file())

    return sorted(source_dir.rglob("*.cha"))


def expected_source_count(corpus_name: str, source_dir: Path) -> int:
    return len(expected_source_transcripts(corpus_name, source_dir))
