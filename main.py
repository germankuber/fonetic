import re
from typing import List
from pydantic import BaseModel
import pyphen


class WordWithSyllables(BaseModel):
    word: str
    syllables: List[str]


class ProcessedText(BaseModel):
    original: str
    cleaned: str
    words: List[WordWithSyllables]


def clean_text(text: str) -> str:
    # Extract contents from parentheses
    paren_content = re.findall(r'\((.*?)\)', text)
    cleaned_paren_words = ' '.join(paren_content)

    # Remove original parentheses
    text_without_parens = re.sub(r'\(.*?\)', '', text)

    # Combine both parts
    combined = f"{text_without_parens} {cleaned_paren_words}"

    # Remove special characters, keep only letters and spaces
    cleaned = re.sub(r'[^a-zA-ZáéíóúüñÁÉÍÓÚÜÑ ]+', '', combined)

    # Normalize spaces
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()

    return cleaned


def split_syllables(word: str, lang: str = 'es_ES') -> List[str]:
    dic = pyphen.Pyphen(lang=lang)
    return dic.inserted(word).split("-")


def process_text_entry(original: str) -> ProcessedText:
    cleaned = clean_text(original)
    words = cleaned.split()
    word_objs = [WordWithSyllables(word=w, syllables=split_syllables(w)) for w in words]
    return ProcessedText(original=original, cleaned=cleaned, words=word_objs)


def main():
    raw_names = [
        "Coco Estudio", "Garden Green", "Untop", "Kokko", "Bodevia", "Crossbikes",
        "Salma Home Deco", "Topaz Banking", "Forza", "Decodam", "Crybaby", "Koth Store",
        "Cocoyerba", "Black Point Agency", "Aquasmile", "Corte Oro", "Blanqueador Coco",
        "Zona Sports", "Proa Ba De Rio (Barco)", "Octo Brand", "Octo Pulse", "Lil Khotto",
        "Turen", "Fa Motores (Bandera)", "Szeta Shoes", "Agrimony (Escudo)(Flor)(Simbolo)(Luna)",
        "Multi-germina", "Casapra", "Meta", "Ima Intima Ambicion", "Turasmedica Viajes (Ala)",
        "Moka", "D Dynamax", "Carniceria Pampa", "Bkh", "Logistech (Honda)",
        "Meet & Quem Soluciones Alimenticias Mq", "Soluciones Medicas", "Fratelli Tutti",
        "Cabaña R.A.G (Casa)", "alma papier", "super afiliado", "esbomay", "rybomli", "bohmteyo",
        "conforama", "sellit", "olas", ".five", "praemie", "ofd", "doctorself", "método /iates",
        "gran fondo demendoza", "amrize", "fracture  gaming", "la napolitana",
        "universidad nacional de hurlingham", "sabri y su tarot»", "sabri y su tarot", "cartent λ"
    ]

    processed_entries: List[ProcessedText] = [process_text_entry(name) for name in raw_names]

    for entry in processed_entries:
        print(entry.model_dump())


if __name__ == "__main__":
    main()
