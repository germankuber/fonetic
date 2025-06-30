from difflib import SequenceMatcher
from models import PhoneticComparison, PhoneticComparisonResult, PhoneticText


def levenshtein_distance(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    # len(s1) >= len(s2)
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]

def levenshtein_similarity(s1: str, s2: str) -> float:
    distance = levenshtein_distance(s1, s2)
    max_len = max(len(s1), len(s2))
    if max_len == 0:
        return 1.0
    return 1 - distance / max_len




def jaro_distance(s1: str, s2: str) -> float:
    s1_len = len(s1)
    s2_len = len(s2)

    if s1_len == 0 and s2_len == 0:
        return 1.0

    match_distance = int(max(s1_len, s2_len) / 2) - 1

    s1_matches = [False] * s1_len
    s2_matches = [False] * s2_len

    matches = 0
    transpositions = 0

    for i in range(s1_len):
        start = max(0, i - match_distance)
        end = min(i + match_distance + 1, s2_len)

        for j in range(start, end):
            if s2_matches[j]:
                continue
            if s1[i] != s2[j]:
                continue
            s1_matches[i] = True
            s2_matches[j] = True
            matches += 1
            break

    if matches == 0:
        return 0.0

    k = 0
    for i in range(s1_len):
        if not s1_matches[i]:
            continue
        while not s2_matches[k]:
            k += 1
        if s1[i] != s2[k]:
            transpositions += 1
        k += 1

    transpositions /= 2

    return (
        (matches / s1_len)
        + (matches / s2_len)
        + ((matches - transpositions) / matches)
    ) / 3.0


def jaro_winkler(s1: str, s2: str, prefix_scale: float = 0.1) -> float:
    jaro_dist = jaro_distance(s1, s2)

    # Find the length of common prefix at the start of the string up to 4 chars
    prefix_len = 0
    max_prefix = 4
    for i in range(min(len(s1), len(s2))):
        if s1[i] == s2[i]:
            prefix_len += 1
        else:
            break
        if prefix_len == max_prefix:
            break

    return jaro_dist + (prefix_len * prefix_scale * (1 - jaro_dist))



def damerau_levenshtein_distance(s1: str, s2: str) -> int:
    d = {}
    lenstr1 = len(s1)
    lenstr2 = len(s2)
    for i in range(-1,lenstr1+1):
        d[(i,-1)] = i+1
    for j in range(-1,lenstr2+1):
        d[(-1,j)] = j+1

    for i in range(lenstr1):
        for j in range(lenstr2):
            cost = 0 if s1[i] == s2[j] else 1
            d[(i,j)] = min(
                d[(i-1,j)] + 1,      # deletion
                d[(i,j-1)] + 1,      # insertion
                d[(i-1,j-1)] + cost  # substitution
            )
            if i and j and s1[i]==s2[j-1] and s1[i-1]==s2[j]:
                d[(i,j)] = min(d[(i,j)], d[(i-2,j-2)] + cost)  # transposition

    return d[(lenstr1-1,lenstr2-1)]

def damerau_levenshtein_similarity(s1: str, s2: str) -> float:
    distance = damerau_levenshtein_distance(s1, s2)
    max_len = max(len(s1), len(s2))
    if max_len == 0:
        return 1.0
    return 1 - distance / max_len


def compare_phonetic_texts_levenshtein(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    comparisons = []

    for w_a in a.phonetic_words:
        p_a = ''.join(w_a.phonetic_syllables)
        for w_b in b.phonetic_words:
            p_b = ''.join(w_b.phonetic_syllables)
            score = levenshtein_similarity(p_a, p_b)

            comparisons.append(PhoneticComparison(
                word_a=w_a.word,
                word_b=w_b.word,
                phonemes_a=p_a,
                phonemes_b=p_b,
                similarity=round(score, 3)
            ))

    return PhoneticComparisonResult(comparisons=comparisons)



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


def compare_phonetic_texts_jaro_winkler(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    comparisons = []

    for w_a in a.phonetic_words:
        p_a = ''.join(w_a.phonetic_syllables)
        for w_b in b.phonetic_words:
            p_b = ''.join(w_b.phonetic_syllables)
            score = jaro_winkler(p_a, p_b)

            comparisons.append(PhoneticComparison(
                word_a=w_a.word,
                word_b=w_b.word,
                phonemes_a=p_a,
                phonemes_b=p_b,
                similarity=round(score, 3)
            ))

    return PhoneticComparisonResult(comparisons=comparisons)

def compare_phonetic_texts_damerau_levenshtein(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    comparisons = []

    for w_a in a.phonetic_words:
        p_a = ''.join(w_a.phonetic_syllables)
        for w_b in b.phonetic_words:
            p_b = ''.join(w_b.phonetic_syllables)
            score = damerau_levenshtein_similarity(p_a, p_b)

            comparisons.append(PhoneticComparison(
                word_a=w_a.word,
                word_b=w_b.word,
                phonemes_a=p_a,
                phonemes_b=p_b,
                similarity=round(score, 3)
            ))

    return PhoneticComparisonResult(comparisons=comparisons)


def compare_phonetic_texts_combined(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    #TODAS LAS SUCCESS PASAN
    comparisons = []

    result_seq = compare_phonetic_texts(a, b)  # SequenceMatcher
    result_jw = compare_phonetic_texts_jaro_winkler(a, b)  # Jaro-Winkler

    for comp_seq, comp_jw in zip(result_seq.comparisons, result_jw.comparisons):
        combined_score = max(comp_seq.similarity, comp_jw.similarity)

        comparisons.append(PhoneticComparison(
            word_a=comp_seq.word_a,
            word_b=comp_seq.word_b,
            phonemes_a=comp_seq.phonemes_a,
            phonemes_b=comp_seq.phonemes_b,
            similarity=round(combined_score, 3)
        ))

    return PhoneticComparisonResult(comparisons=comparisons)

