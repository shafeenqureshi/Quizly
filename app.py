import streamlit as st

from quizly import config, llm
from quizly.errors import QuizlyError
from quizly.extract import extract

st.set_page_config(page_title="Quizly", page_icon="📚")
state = st.session_state


def run(work, *args):
    """Runs a Gemini call with a spinner; shows problems in plain words."""
    try:
        with st.spinner("Working on it..."):
            return work(*args)
    except QuizlyError as error:
        st.error(str(error))


def source(number, quote=None):
    label, text = state.parts[number - 1]
    st.caption(f"📖 {label}" + (f': "{quote}"' if quote else ""))


with st.sidebar:
    st.title("📚 Quizly")
    agreed = st.checkbox("I understand that my file's text is sent to Google Gemini, which may use it to improve its products, or to Groq as a backup.")
    files = st.file_uploader("Notes or textbook", type=list(config.FILE_TYPES), accept_multiple_files=True, disabled=not agreed)
    language = st.selectbox("Language", ["the language of the material", "English", "Urdu", "Roman Urdu"])

files = files if agreed else []
key = [f.file_id for f in files]
if state.get("key") != key:  # files changed: start fresh
    state.clear()
    state.key, state.parts, state.problems, state.chat = key, [], [], []
    for file in files:
        try:
            state.parts += extract(file.name, file.getvalue())
        except QuizlyError as error:
            state.problems.append(str(error))
for problem in state.problems:
    st.error(problem)
if not state.parts:
    st.header("Turn your notes into study material")
    st.info("Tick the box on the left, then upload a PDF, DOCX, PPTX, TXT or MD file.")
    st.stop()
st.success(f"Ready: {len(state.parts)} pages or parts with text")

summary_tab, cards_tab, quiz_tab, ask_tab = st.tabs(["Summary", "Flashcards", "Quiz", "Ask"])

with summary_tab:
    if st.button("Create summary", type="primary"):
        state.summary = run(llm.summary, state.parts, language) or state.get("summary")
    if state.get("summary"):
        st.write(state.summary.overview)
        for section in state.summary.items:
            st.subheader(section.title)
            st.write(section.body)
            source(section.source, section.quote)

with cards_tab:
    count = st.slider("Cards", 5, 30, 10)
    if st.button("Create flashcards", type="primary"):
        if new := run(llm.flashcards, state.parts, count, language):
            state.cards, state.card, state.flipped = new.items, 0, False
    if state.get("cards"):
        card = state.cards[state.card]
        with st.container(border=True):
            st.caption(f"Card {state.card + 1} of {len(state.cards)}")
            st.subheader(card.front)
            if state.flipped:
                st.write(card.back)
                source(card.source, card.quote)

        def move(step):
            state.card, state.flipped = (state.card + step) % len(state.cards), False

        def flip():
            state.flipped = not state.flipped

        left, middle, right = st.columns(3)
        left.button("Previous", on_click=move, args=(-1,), width="stretch")
        middle.button("Flip", on_click=flip, width="stretch")
        right.button("Next", on_click=move, args=(1,), width="stretch")

with quiz_tab:
    count = st.slider("Questions", 3, 20, 5)
    difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard"], index=1)
    if st.button("Create quiz", type="primary"):
        if new := run(llm.quiz, state.parts, count, difficulty, language):
            state.quiz, state.answers = new.items, None
            state.round = state.get("round", 0) + 1  # new widget keys, so no old answers
    if state.get("quiz") and state.answers is None:
        with st.form("quiz_form"):
            picked = [
                st.radio(f"{n}. {q.prompt}", range(len(q.options)), index=None, format_func=q.options.__getitem__, key=f"q{state.round}_{n}")
                for n, q in enumerate(state.quiz, 1)
            ]
            if st.form_submit_button("Submit (blank counts as wrong)", type="primary"):
                state.answers = picked
                st.rerun()
    elif state.get("quiz"):
        score = sum(a == q.correct_index for a, q in zip(state.answers, state.quiz))
        st.metric("Score", f"{score} / {len(state.quiz)}")
        for n, (answer, q) in enumerate(zip(state.answers, state.quiz), 1):
            st.markdown(f"{'✅' if answer == q.correct_index else '❌'} **{n}. {q.prompt}**")
            st.write(f"Your answer: {'none' if answer is None else q.options[answer]}")
            st.write(f"Correct answer: {q.options[q.correct_index]}")
            st.write(q.explanation)
            source(q.source, q.quote)
        if st.button("Try again"):
            state.answers, state.round = None, state.round + 1
            st.rerun()

with ask_tab:
    for message in state.chat:
        with st.chat_message(message["role"]):
            st.write(message["text"])
            for number in message.get("sources", []):
                with st.expander(f"[{number}] {state.parts[number - 1][0]}"):
                    st.text(state.parts[number - 1][1])
    if question := st.chat_input("Ask about your material"):
        if answer := run(llm.ask, state.parts, state.chat, question):
            state.chat += [{"role": "user", "text": question}, {"role": "assistant", "text": answer[0], "sources": answer[1]}]
            st.rerun()
