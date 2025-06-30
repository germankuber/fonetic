import re
import subprocess
import json
from typing import List, Dict
from pydantic import BaseModel
import pyphen
from pathlib import Path
from difflib import SequenceMatcher

# ---------- MODELOS ----------

class WordWithSyllables(BaseModel):
    word: str
    syllables: List[str]

class ProcessedText(BaseModel):
    original: str
    cleaned: str
    words: List[WordWithSyllables]

class PhoneticWord(BaseModel):
    word: str
    phonetic_syllables: List[str]

class PhoneticText(BaseModel):
    original: str
    phonetic_words: List[PhoneticWord]
class PhoneticResult(BaseModel):
    processed: ProcessedText
    phonetic: PhoneticText



class PhoneticComparison(BaseModel):
    word_a: str
    word_b: str
    phonemes_a: str
    phonemes_b: str
    similarity: float

class PhoneticComparisonResult(BaseModel):
    comparisons: List[PhoneticComparison]
# ---------- CACHE ----------

phonetic_cache: Dict[str, str] = {}
CACHE_FILE = Path("phonetic_cache.json")

def load_cache():
    global phonetic_cache
    if CACHE_FILE.exists():
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            phonetic_cache.update(json.load(f))

def save_cache():
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(phonetic_cache, f, ensure_ascii=False, indent=2)

# ---------- FUNCIONES PRINCIPALES ----------

def simplify_ipa(ipa: str) -> str:
    return ipa.replace("_", "").replace("ˈ", "").replace("ˌ", "").strip()

def get_phonetic_syllable(syllable: str) -> str:
    syllable = syllable.lower()

    if syllable in phonetic_cache:
        return phonetic_cache[syllable]

    try:
        result = subprocess.run(
            ['espeak', '-v', 'es', '-q', '--ipa=3', syllable],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True
        )
        ipa = result.stdout.strip()
        simplified = simplify_ipa(ipa)
        phonetic_cache[syllable] = simplified
        return simplified
    except Exception:
        return syllable  # fallback

def clean_text(text: str) -> str:
    text = text.replace("-", " ")  
    paren_content = re.findall(r'\((.*?)\)', text)
    cleaned_paren_words = ' '.join(paren_content)
    text_without_parens = re.sub(r'\(.*?\)', '', text)
    combined = f"{text_without_parens} {cleaned_paren_words}"
    cleaned = re.sub(r'[^a-zA-ZáéíóúüñÁÉÍÓÚÜÑ ]+', '', combined)
    return re.sub(r'\s+', ' ', cleaned).strip()


def split_syllables(word: str, lang: str = 'es_ES') -> List[str]:
    dic = pyphen.Pyphen(lang=lang)
    return dic.inserted(word).split("-")

def process_text_entry(original: str) -> ProcessedText:
    cleaned = clean_text(original)
    words = cleaned.split()
    word_objs = [WordWithSyllables(word=w, syllables=split_syllables(w)) for w in words]
    return ProcessedText(original=original, cleaned=cleaned, words=word_objs)

def convert_to_phonetic(processed: ProcessedText) -> PhoneticResult:
    phonetic_words = []
    for w in processed.words:
        phonetic = [get_phonetic_syllable(s) for s in w.syllables]
        phonetic_words.append(PhoneticWord(word=w.word, phonetic_syllables=phonetic))
    phonetic_text = PhoneticText(original=processed.original, phonetic_words=phonetic_words)
    return PhoneticResult(processed=processed, phonetic=phonetic_text)



def convert_array_to_phonetic_results(words: List[str]) -> List[PhoneticResult]:
    """
    Takes a list of words and returns a list of PhoneticResult,
    one for each word.
    """
    results = []
    for word in words:
        processed = process_text_entry(word)
        result = convert_to_phonetic(processed)
        results.append(result)
    return results
    
def compare_phonetic_texts(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    comparisons = []

    for w_a in a.phonetic_words:
        p_a = ''.join(w_a.phonetic_syllables)
        for w_b in b.phonetic_words:
            p_b = ''.join(w_b.phonetic_syllables)
            score = SequenceMatcher(None, p_a, p_b).ratio()

            comparisons.append(PhoneticComparison(
                word_a=w_a.word,
                word_b=w_b.word,
                phonemes_a=p_a,
                phonemes_b=p_b,
                similarity=round(score, 3)
            ))

    return PhoneticComparisonResult(comparisons=comparisons)



def print_phonetic_comparison_result(
    result_a: PhoneticResult,
    result_b: PhoneticResult,
    comparison: PhoneticComparisonResult,
    index: int
):
    has_green = False
    has_yellow = False

    for comp in comparison.comparisons:
        if comp.similarity >= 0.9:
            has_green = True
        elif comp.similarity >= 0.4:
            has_yellow = True

    if has_green:
        title_color = "\033[92m"  # verde
    elif has_yellow:
        title_color = "\033[93m"  # amarillo
    else:
        title_color = "\033[91m"  # rojo

    reset = "\033[0m"

    print(f"\n🆚 [{index}] Comparing: {title_color}{result_a.processed.original}  vs  {result_b.processed.original}{reset}")

    for comp in comparison.comparisons:
        sim = comp.similarity

        if sim >= 0.9:
            color = "\033[92m"
        elif sim >= 0.4:
            color = "\033[93m"
        else:
            color = "\033[91m"

        print(
            f"{color}{comp.word_a:<15} vs {comp.word_b:<15} "
            f"→ {sim:.2f}  ({comp.phonemes_a} vs {comp.phonemes_b}){reset}"
        )

    print("===========================================================")


def compare_batches(name: str, list_1: List[str], list_2: List[str]):
    results_1 = convert_array_to_phonetic_results(list_1)
    results_2 = convert_array_to_phonetic_results(list_2)

    comparisons_by_pair = []

    for a, b in zip(results_1, results_2):
        comparison = compare_phonetic_texts(a.phonetic, b.phonetic)
        comparisons_by_pair.append((a, b, comparison))

    for i, (a, b, comparison) in enumerate(comparisons_by_pair):
        print_phonetic_comparison_result(a, b, comparison, index=i)


# ---------- MAIN ----------

def main():
    load_cache()

    success_1 = [
    "Coco Estudio",
    "Garden Green",
    "Untop",
    "Kokko",
    "Untop",
    "Bodevia",
    "Crossbikes",
    "Salma Home Deco",
    "Topaz Banking",
    "Forza",
    "Decodam",
    "Crybaby",
    "Koth Store",
    "Cocoyerba",
    "Black Point Agency",
    "Aquasmile",
    "Corte Oro",
    "Blanqueador Coco",
    "Zona Sports",
    "Proa Ba De Rio (Barco)",
    "Octo Brand",
    "Octo Pulse",
    "Lil Khotto",
    "Turen",
    "Fa Motores (Bandera)",
    "Szeta Shoes",
    "Agrimony (Escudo)(Flor)(Simbolo)(Luna)",
    "Multi-germina",
    "Casapra",
    "Meta",
    "Meta",
    "Ima Intima Ambicion",
    "Turasmedica Viajes (Ala)",
    "Moka",
    "D Dynamax",
    "Carniceria Pampa",
    "Bkh",
    "Logistech (Honda)",
    "Meet & Quem Soluciones Alimenticias Mq",
    "Soluciones Medicas",
    "Fratelli Tutti",
    "Cabaña R.A.G (Casa)"
]

    success_2 = [
        "Coto", "Top Garden", "Top Garden", "Coto", "Top House", "La Bodega", "Stone Cross",
        "Decor @ Home Studio", "Top House", "Bioforce", "decor@ Home Design", "Crabi", "Coto",
        "Ecoto", "Super Black", "Aqua 90", "Escudo De Oro", "Cotot", "B Zona Bowling",
        "Pro Bar Coto", "Octo", "Octo", "Coto", "Turar", "Fa Producciones + Diseños",
        "Vezeta Store", "Amony", "Gemcima", "Celebre En Casa", "Meta Desarrollos",
        "Meta Envios", "Ima Reinventando Formas De Acceso A La Medicina", "Turar", "La Mocca",
        "Dinagas", "Pampa De Guanacos", "Bch", "El Logista", "Quem Tienda De Frio",
        "Medcenter Solutions", "Fratelli", "De Pastura Mercado Consciente"
    ]

    fail_1 = [
        "alma papier", "super afiliado", "esbomay", "rybomli", "bohmteyo", "conforama", "sellit",
        "olas", ".five", "praemie", "ofd", "doctorself", "método /iates", "gran fondo demendoza",
        "amrize", "fracture  gaming", "la napolitana", "universidad nacional de hurlingham",
        "sabri y su tarot»", "sabri y su tarot", "cartent λ"
    ]

    fail_2 = [
        "pupe", "crom", "droma", "coto", "mañanas informales", "el logista", "duoclean",
        "richet", "vale", "brum", "opodo", "toradex", "mundo coto", "dinatecnica",
        "la casa de los pajaros (aves)", "cristaparin", "tesla patricios", "mega men",
        "activity", "schock-ba helado artesanal", "indiana motor"
    ]

    compare_batches("success", success_1, success_2)
    # compare_batches("fail", fail_1, fail_2)

    save_cache()



if __name__ == "__main__":
    main()
