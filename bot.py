import telebot
from dotenv import load_dotenv
import os
from telebot import types
import random
from flask import Flask, request

correcti_answers = []

load_dotenv()
bot = telebot.TeleBot(os.getenv("BOT_TOKEN"))
app = Flask(__name__)

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "salom quiz botiga xush kelibsiz! \n /quiz buyrug'ini yuboring va o'yinni boshlang!")

def generate_questions():
    operation=random.choice(list(["+", "-", "X", "/"]))
    num1=random.randint(1, 100)
    num2=random.randint(1, 100)

    if operation == "+":
        answer = num1 + num2
    elif operation == "-":
        answer = num1 - num2
    elif operation == "X":
        answer = num1 * num2
    elif operation == "/":
        answer = num1 / num2

    questions = {f"{num1} {operation} {num2} = ?"}
    return questions, answer

def quiz():
    questions, correct = generate_questions()

    wrong1 = random.randint(1, 100)
    wrong2 = random.randint(1, 100)

    options = [correct, wrong1, wrong2]
    random.shuffle(options)

    markup = types.InlineKeyboardMarkup(row_width=3)

    for answer in options:
        if answer == correct:
            markup.add(types.InlineKeyboardButton(str(answer), callback_data=f'correct {correct}'))
        else:
            markup.add(types.InlineKeyboardButton(str(answer), callback_data=f'wrong {answer}'))
    return questions, correct, markup
    markup = types.InlineKeyboardMarkup(row_width=3)
  
    return markup

@bot.message_handler(commands=['quiz'])
def quiz_handler(message):
    question, correct, markup = quiz()
    message = bot.send_message(message.chat.id, question, reply_markup=markup)

    correct_answers = [message.message_id] = correct

@bot.callback_query_handler(func=lambda call: True)
def checking(call):
    message_id = call.message.message_id

    if message_id not in correcti_answers:
        if call.data.startswith('correct'):
            bot.answer_callback_query(call.id, "To'g'ri javob!")
        else:
            bot.answer_callback_query(call.id, "Noto'g'ri javob!")

        quesations, correct, markup = quiz()
        message = bot.send_message(call.message.chat.id, quesations, reply_markup=markup)
        correcti_answers[message.message_id] = correct



@app.route('/webhook', methods=['POST'])
def webhook():  
    json_str = request.get_data().decode('UTF-8')
    update = telebot.types.Update.de_json(json_str)
    bot.process_new_updates([update])
    return 'ok', 200

if __name__ == '__main__':
    bot.remove_webhook()
    bot.set_webhook(url='https://math-quiz-bot-faue.onrender.com/webhook')
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))



bot.infinity_polling()