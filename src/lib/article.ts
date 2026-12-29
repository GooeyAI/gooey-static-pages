/** "an Amharic", "a Swahili": a language's name with its article (article() in scripts/language_faq.py). */
export const article = (lang: string): string =>
  `${/^[AEIOU]/.test(lang) ? "an" : "a"} ${lang}`;
