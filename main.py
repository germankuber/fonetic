from operator import index
import re
import subprocess
import json
from typing import List, Dict
import pyphen
from pathlib import Path
from pydantic import BaseModel
import pandas as pd

from compare_phonetic import compare_phonetic_texts, compare_phonetic_texts_combined, compare_phonetic_texts_damerau_levenshtein, compare_phonetic_texts_jaro_winkler, compare_phonetic_texts_levenshtein
from models import  PhoneticComparisonResult, PhoneticResult, PhoneticText, PhoneticWord, ProcessedText, WordWithSyllables

# ---------- MODELOS ----------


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
        elif comp.similarity >= 0.5:
            has_yellow = True

    if has_green:
        title_color = "\033[92m"  # verde
    elif has_yellow:
        title_color = "\033[93m"  # amarillo
    else:
        title_color = "\033[91m"  # rojo

    reset = "\033[0m"

    print(f"🆚 [{index}] Comparing: {title_color}{result_a.processed.original}  vs  {result_b.processed.original}{reset}")


    # if not has_green and not has_yellow:
    #     for comp in comparison.comparisons:
    #         sim = comp.similarity

    #         if sim >= 0.9:
    #             color = "\033[92m"
    #         elif sim >= 0.5:
    #             color = "\033[93m"
    #         else:
    #             color = "\033[91m"

    #         print(
    #             f"{color}{comp.word_a:<15} vs {comp.word_b:<15} "
    #             f"→ {sim:.2f}  ({comp.phonemes_a} vs {comp.phonemes_b}){reset}"
    #         )

    # print("===========================================================")


class AlgorithmComparison(BaseModel):
    algorithm_name: str
    result: PhoneticComparisonResult
    
    def __init__(self, algorithm_name: str, result: PhoneticComparisonResult):
        super().__init__(algorithm_name=algorithm_name, result=result)

class BatchPhoneticComparison(BaseModel):
    brand_1: PhoneticResult
    brand_2: PhoneticResult
    comparisons: List[AlgorithmComparison]
    
    def __init__(self, brand_1: PhoneticResult, brand_2: PhoneticResult, comparisons: List[AlgorithmComparison]):
        super().__init__(brand_1=brand_1, brand_2=brand_2, comparisons=comparisons)


def compare_lists(name: str, list_1: List[str], list_2: List[str]) -> List[BatchPhoneticComparison]:
    results_1 = convert_array_to_phonetic_results(list_1)
    results_2 = convert_array_to_phonetic_results(list_2)

    comparisons_by_pair: List[BatchPhoneticComparison] = []

    for brand_1, brand_2 in zip(results_1, results_2):
        comparisons = [
            AlgorithmComparison('sequence_matcher', compare_phonetic_texts(brand_1.phonetic, brand_2.phonetic)),
            AlgorithmComparison('levenshtein', compare_phonetic_texts_levenshtein(brand_1.phonetic, brand_2.phonetic)),
            AlgorithmComparison('jaro_winkler', compare_phonetic_texts_jaro_winkler(brand_1.phonetic, brand_2.phonetic)),
            AlgorithmComparison('damerau_levenshtein', compare_phonetic_texts_damerau_levenshtein(brand_1.phonetic, brand_2.phonetic)),
            AlgorithmComparison('combined', compare_phonetic_texts_combined(brand_1.phonetic, brand_2.phonetic)),
        ]
        comparisons_by_pair.append(BatchPhoneticComparison(brand_1=brand_1, brand_2=brand_2, comparisons=comparisons))

    return comparisons_by_pair
# ---------- MAIN ----------

def export_comparisons_to_excel(comparisons: List[BatchPhoneticComparison], filename: str):
    # Asume que todos los pares tienen los mismos algoritmos y orden
    algorithm_names = [comp.algorithm_name for comp in comparisons[0].comparisons]
    rows = []
    for pair in comparisons:
        row = {
            'Brand 1': pair.brand_1.processed.original,
            'Brand 2': pair.brand_2.processed.original
        }
        for comp in pair.comparisons:
            # Tomamos el primer resultado de la lista de comparaciones (usualmente 1 a 1)
            if comp.result.comparisons:
                row[comp.algorithm_name] = comp.result.comparisons[0].similarity
            else:
                row[comp.algorithm_name] = None
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_excel(filename, index=False)

def export_multiple_comparisons_to_excel(comparisons_list: list, section_names: list, filename: str):
    # comparisons_list: List[List[BatchPhoneticComparison]]
    # section_names: List[str]
    all_rows = []
    for idx, comparisons in enumerate(comparisons_list):
        if idx > 0:
            # Add a blank row between sections
            all_rows.append({})
        for pair in comparisons:
            row = {
                'Brand 1': pair.brand_1.processed.original,
                'Brand 2': pair.brand_2.processed.original
            }
            for comp in pair.comparisons:
                if comp.result.comparisons:
                    row[comp.algorithm_name] = comp.result.comparisons[0].similarity
                else:
                    row[comp.algorithm_name] = None
            all_rows.append(row)
    df = pd.DataFrame(all_rows)
    df.to_excel(filename, index=False)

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
        "alma papier",
    "alma papier",
    "alma papier",
    "super afiliado",
    "super afiliado",
    "super afiliado",
    "esbomay",
    "rybomli",
    "bohmteyo",
    "conforama",
    "sellit",
    "olas",
    ".five",
    ".five",
    "praemie",
    "ofd",
    "doctorself",
    "doctorself",
    "método /iates",
    "gran fondo demendoza",
    "amrize",
    "amrize",
    "fracture  gaming",
    "fracture  gaming",
    "la napolitana",
    "la napolitana",
    "universidad nacional de hurlingham",
    "sabri y su tarot»",
    "sabri y su tarot",
    "cartent λ"
    ]

    fail_2 = [
       "atea a",
    "farm frites",
    "data manager",
    "d sports",
    "pupe moda",
    "pupe",
    "crom",
    "droma",
    "coto",
    "mañanas informales",
    "el logista",
    "duoclean",
    "richet",
    "vale",
    "brum",
    "opodo",
    "toradex",
    "mundo coto",
    "dinatecnica",
    "la casa de los pajaros (aves)",
    "cristaparin",
    "tesla patricios",
    "mega men",
    "activity",
    "schock-ba helado artesanal",
    "indiana motor",
    "comunidad coto super beneficios",
    "escudo de cristal",
    "gabriela pipman",
    "argentinos al mundo"
    ]

    print("==================== SUCCESS ====================")
    success_comparisons = compare_lists("success", success_1, success_2)
    print("==================== FAIL ====================")
    fail_comparisons = compare_lists("fail", fail_1, fail_2)
    export_multiple_comparisons_to_excel(
        [success_comparisons, fail_comparisons],
        ["success", "fail"],
        "comparisons.xlsx"
    )
    # print("==================== FAIL ====================")
    # compare_batches("fail", fail_1, fail_2)

    save_cache()



if __name__ == "__main__":
    main()
