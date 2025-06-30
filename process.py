import json
from pathlib import Path
import re
import subprocess
from typing import Dict, List

import pyphen

from models import PhoneticResult, PhoneticText, PhoneticWord, ProcessedText, WordWithSyllables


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
        return syllable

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
    results = []
    for word in words:
        processed = process_text_entry(word)
        result = convert_to_phonetic(processed)
        results.append(result)
    return results