# Spec: Quizly (small version)

Cut down on 2026-12-14 at the user's request: upload a file and it works.

1. Upload one or more PDF, DOCX, PPTX, TXT or MD files (50 MB each). A bad or scanned file gives a clear message; the others still work.
2. Before uploading, the user accepts that the text goes to Google Gemini, which may use it on the free tier, or to Groq as a backup.
3. **Summary:** overview and titled sections.
4. **Flashcards:** choose 5 to 30; previous, flip, next.
5. **Quiz:** choose 3 to 20 questions and difficulty; multiple choice and true/false. Answers stay hidden until submit. Code does the scoring. Can be retaken.
6. **Ask:** chat that answers only from the material, shows its sources, and says so when the answer is not there.
7. Every summary section, card and question shows its page and a quote. Code checks that the quote is in the file and drops items where it is not, so fewer items than requested may appear.
8. Output in the material's language, English, Urdu or Roman Urdu.

**Not included:** saving after the page is closed, courses, export, OCR for scans, logins.
