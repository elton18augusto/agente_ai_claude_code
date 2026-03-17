COURSES = [
    {"id": 1,
     "name": "Eletricista + NR10",
     "description": "Curso completo de eletricista com certificação NR10."
     },
    {"id": 2,
     "name": "Instalador de Energia Solar",
     "description": "Aprenda a instalar e manter painéis solares \
residenciais e comerciais."
     },
    {"id": 3,
     "name": "Instalador de Ar-Condicionado + NR35",
     "description": "Curso completo de instalador de ar-condicionado com \
certificação NR35."
     },
    {"id": 4,
     "name": "Mestre de Obras",
     "description": "Formação completa para atuar como mestre de obras na \
construção civil."
     }
]

COURSE_PRICE = {
    1: {"valor_matricula": 299.00,
        "valor_cartao_credito": 3000.00,
        "parcelas_cartao_credito": 12,
        "valor_boleto": 3500.00,
        "parcelas_boleto": 10,
        "valor_pix": 2500.00
        },
    2: {"valor_matricula": 299.00,
        "valor_cartao_credito": 1500.00,
        "parcelas_cartao_credito": 12,
        "valor_boleto": 1800.00,
        "parcelas_boleto": 3,
        "valor_pix": 1200.00
        },
    3: {"valor_matricula": 299.00,
        "valor_cartao_credito": 1500.00,
        "parcelas_cartao_credito": 12,
        "valor_boleto": 1800.00,
        "parcelas_boleto": 3,
        "valor_pix": 1200.00
        },
    4: {"valor_matricula": 299.00,
        "valor_cartao_credito": 5000.00,
        "parcelas_cartao_credito": 12,
        "valor_boleto": 6000.00,
        "parcelas_boleto": 14,
        "valor_pix": 4500.00
        },
}

COURSE_START_DATES = {
    1: ["2026-01-08 08:00:00", "2026-03-01 18:00:00"],
    2: ["2026-02-01 18:00:00", "2026-02-15 18:00:00", "2026-03-01 08:00:00"],
    3: ["2026-02-15 18:00:00", "2026-02-25 18:00:00"],
    4: ["2026-03-25 08:00:00"],
}

UNAVAILABLE_VISIT_DATES = [
    "2026-01-17",
    "2026-01-18",
    "2026-01-19",
]

COURSE_PHOTOS = {
    1: ["eletricista-1.png", "eletricista-2.png"],
    2: ["solar-1.png"],
    3: ["ar-1.png", "ar-2.png", "ar-3.png"],
    4: ["mestre-1.png", "mestre-2.png"],
}


LEADS = [
    {"lead_name": "Ivo Colen", "lead_phone": "81981076530"},
]
