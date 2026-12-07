import os
import random
import asyncio
from openai import OpenAI
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

questions = {
    "Part 1": [
        "Do you enjoy reading books? Why?",
        "What do you usually do in your free time?",
        "Describe your hometown.",
        "Do you prefer studying alone or with others?",
        "What kind of music do you enjoy?",
        "How often do you use the Internet?",
        "What is your favourite season?",
        "Do you enjoy travelling?"
    ],

    "Part 2": [
        """Describe a person who has influenced your life.
        You should say:
        - Who this person is
        - How you met this person
        - What qualities this person has
        - Explain why this person influenced you.""",

        """Describe an unforgettable experience.
        You should say:
        - What happened
        - When it happened
        - Who was with you
        - Explain why you remember it.""",

        """Describe a book that you enjoyed reading.
        You should say:
        - What the book was
        - When you read it
        - What it was about
        - Explain why you liked it."""
    ],

    "Part 3": [
        "Why is education important for society?",
        "How has technology changed communication?",
        "Should young people learn foreign languages?",
        "What are the advantages of living in a big city?",
        "How can governments protect the environment?",
        "Is online education as effective as traditional education?"
    ]
}

keyboard = [
    ["Speaking Part 1", "Speaking Part 2"],
    ["Speaking Part 3", "My Result"],
    ["Help"]
]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "Welcome to AI CEFR Speaking Practice! 🎓\n\n"
        "Choose a Speaking part below.\n\n"
        "You can send your answer as text or a voice message.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True
        )
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.message
    text = message.text

    if text == "Help":
        await message.reply_text(
            "Choose Part 1, Part 2 or Part 3.\n"
            "Answer the question using text or voice.\n"
            "AI will assess your answer."
        )
        return

    if text == "My Result":
        result = context.user_data.get("result", "No results yet.")
        await message.reply_text(result)
        return

    if text in ["Speaking Part 1", "Speaking Part 2", "Speaking Part 3"]:

        part = text.replace("Speaking ", "")
        context.user_data["part"] = part

        question = random.choice(questions[part])
        context.user_data["question"] = question

        await message.reply_text(
            f"🎯 {part}\n\n{question}\n\n"
            "Send your answer as text or voice."
        )
        return

    part = context.user_data.get("part")

    if not part:
        await message.reply_text(
            "Please choose a Speaking part first."
        )
        return

    answer = ""

    if message.voice:

        await message.reply_text("🎧 Listening to your answer...")

        voice_file = await message.voice.get_file()
        file_path = f"/tmp/{message.from_user.id}_voice.ogg"

        await voice_file.download_to_drive(file_path)

        def transcribe():
            with open(file_path, "rb") as audio:
                response = client.audio.transcriptions.create(
                    model="gpt-4o-mini-transcribe",
                    file=audio
                )
            return response.text

        try:
            answer = await asyncio.to_thread(transcribe)
        except Exception as e:
            await message.reply_text(
                "Voice recognition error. Please try again."
            )
            return
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

    elif text:
        answer = text

    else:
        return

    question = context.user_data.get("question", "")

    await message.reply_text(
        "⏳ AI is checking your answer. Please wait..."
    )

    prompt = f"""
You are an experienced CEFR English Speaking examiner.

Evaluate the student's answer.

Speaking part: {part}
Question: {question}
Student's answer: {answer}

Evaluate the answer using a 75-point practice scale.

Consider:
1. Grammar
2. Vocabulary
3. Fluency and coherence
4. Task achievement and relevance

Give:
- Estimated score out of 75
- Estimated CEFR level (A1, A2, B1, B2 or C1)
- Grammar mistakes with corrections
- Vocabulary improvements
- Detailed feedback
- A better example answer at C1 level

Be fair and supportive.
Do not claim that this is an official CEFR examination score.

Answer in English, but explain difficult mistakes in Uzbek.
"""

    def evaluate():
        return client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional English teacher."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.5
        )

    try:
        response = await asyncio.to_thread(evaluate)
        feedback = response.choices[0].message.content

        context.user_data["result"] = feedback

        if len(feedback) > 4000:
            for i in range(0, len(feedback), 4000):
                await message.reply_text(feedback[i:i+4000])
        else:
            await message.reply_text(feedback)

    except Exception as e:
        await message.reply_text(
            "Something went wrong. Please try again."
        )


def main():

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(
            filters.TEXT | filters.VOICE,
            handle_message
        )
    )

    print("CEFR Speaking Bot is running!")

    app.run_polling()


if __name__ == "__main__":
    main()

2. Kerakli kutubxonalar

Yangi fayl yarating: "requirements.txt"

Ichiga yozing:

python-telegram-bot
openai

3. Muhim!

Bot ishlashi uchun ikkita maxfiy kalit kerak:

- "BOT_TOKEN" — BotFather orqali olinadi.
- "OPENAI_API_KEY" — OpenAI API orqali olinadi.

Ularni hostingdagi environment variables bo‘limiga kiritish kerak.

Eslatma: OpenAI API ishlatish pullik bo‘lishi mumkin.

4. Keyingi qadam

Avval "bot.py" kodini GitHub'ga joylashtiring.

Tayyor bo‘lgach, skrinshot yuboring. Keyin uni PythonAnywhere orqali ishga tushirishni ko‘rsataman.
