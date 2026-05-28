import logging
import json
import os
import datetime
from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    CommandHandler, 
    MessageHandler, 
    filters, 
    ConversationHandler
)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

estados = NOME, APARELHO, DEFEITO, VALOR, NUMERO, LAUDO, BUSCAR_NUMERO = range(7)

arquivo_json = 'os.json'

load_dotenv(dotenv_path=".env/.env")
key_token = os.getenv("KEY_TOKEN")

if not os.path.exists(arquivo_json):
        with open(arquivo_json, 'w', encoding='utf-8') as arq:
            json.dump([], arq, indent=4, ensure_ascii=False)


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(chat_id=update.effective_chat.id, text="Recebi uma mensagem")


async def cadastro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(chat_id=update.effective_chat.id, text="Qual o nome do cliente")
    return NOME


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ['📋 CADASTRO'],
        ['🔍 BUSCAR'],
        ['📊 RELATORIOS']
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard)
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Olá, Bem vindo ao sistema de OS, o que deseja fazer?",
        reply_markup=reply_markup
    )
        

async def receber_nome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['nome'] = update.message.text
    await context.bot.send_message(chat_id=update.effective_chat.id, text="qual o modelo do aparelho?")
    return APARELHO


async def receber_aparelho(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['aparelho'] = update.message.text
    await context.bot.send_message(chat_id=update.effective_chat.id, text="qual o defeito do aparelho")
    return DEFEITO


async def receber_defeito(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['defeito'] = update.message.text
    await context.bot.send_message(chat_id=update.effective_chat.id, text="qual o valor cobrado?")
    return VALOR


async def receber_valor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['valor'] = update.message.text
    await context.bot.send_message(chat_id=update.effective_chat.id, text="qual o numero da OS?")
    return NUMERO


async def receber_numero(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['numero'] = update.message.text
    await context.bot.send_message(chat_id=update.effective_chat.id, text="qual o laudo tecnico")
    return LAUDO


async def receber_laudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['laudo'] = update.message.text
    await context.bot.send_message(chat_id=update.effective_chat.id, text="OS registrado com sucesso!")

    with open(arquivo_json, 'r', encoding='utf-8') as arq:
        dados = json.load(arq)

        context.user_data['data'] = str(datetime.date.today())
        context.user_data['atendente'] = str(update.effective_user.first_name)
        dados.append(dict(context.user_data))

        with open(arquivo_json, 'w', encoding='utf-8') as arq:
            json.dump(dados, arq, indent=4, ensure_ascii=False)

    return ConversationHandler.END


async def buscar_os(update: Update, context: ContextTypes.DEFAULT_TYPE):
    argumento = context.args[0]
    
    with open(arquivo_json, 'r', encoding='utf-8') as arq:
        dados = json.load(arq)

    for os in dados:
        if os['numero'] == argumento:
            await context.bot.send_message(chat_id=update.effective_chat.id, text=f"🔧 OS #{os['numero']}\n\n🗓️ Data: {os['data']}\n👤 Cliente: {os['nome']}\n📱 Aparelho: {os['aparelho']}\n❌ Defeito: {os['defeito']}\n💲 Valor: {os['valor']}\n\n🔔 Laudo do tecnico: {os['laudo']}\n\n👥 Atendente: {os['atendente']}")
            break
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="OS não encontrada.")
    

async def processar_numero(update: Update, context: ContextTypes.DEFAULT_TYPE):
    numero = update.message.text

    with open(arquivo_json, 'r', encoding='utf-8') as arq:
        numero_digitado = json.load(arq)

    for os in numero_digitado:
        if os['numero'] == numero:
            await context.bot.send_message(chat_id=update.effective_chat.id, text=f"🔧 OS #{os['numero']}\n\n🗓️ Data: {os['data']}\n👤 Cliente: {os['nome']}\n📱 Aparelho: {os['aparelho']}\n❌ Defeito: {os['defeito']}\n💲 Valor: {os['valor']}\n\n🔔 Laudo do tecnico: {os['laudo']}\n\n👥 Atendente: {os['atendente']}")
            break
        
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="OS não encontrada.")
    return ConversationHandler.END

async def buscar(update: Update, context: ContextTypes.DEFAULT_TYPE):
     await context.bot.send_message(chat_id=update.effective_chat.id, text="qual o numero da OS?")
     return BUSCAR_NUMERO


async def relatorio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(chat_id=update.effective_chat.id, text="em breve!")
        

if __name__ == '__main__':
    application = ApplicationBuilder().token(key_token).build()
    

    conv_handler = ConversationHandler(
    entry_points=[CommandHandler('start', start),
                  MessageHandler(filters.Text(['📋 CADASTRO']), cadastro),
                  MessageHandler(filters.Text(['🔍 BUSCAR']), buscar),
                  MessageHandler(filters.Text(['📊 RELATORIOS']), relatorio)
                  ],

    states={
        NOME: [MessageHandler(filters.TEXT & ~filters.COMMAND, receber_nome)],
        APARELHO: [MessageHandler(filters.TEXT & ~filters.COMMAND, receber_aparelho)],
        DEFEITO: [MessageHandler(filters.TEXT & ~filters.COMMAND, receber_defeito)],
        VALOR: [MessageHandler(filters.TEXT & ~filters.COMMAND, receber_valor)],
        NUMERO: [MessageHandler(filters.TEXT & ~filters.COMMAND, receber_numero)],
        LAUDO: [MessageHandler(filters.TEXT & ~filters.COMMAND, receber_laudo)],
        BUSCAR_NUMERO: [MessageHandler(filters.TEXT & ~filters.COMMAND, processar_numero)]
    },

    fallbacks=[]
)
    

    application.add_handler(conv_handler)
    application.add_handler(CommandHandler('buscar', buscar_os))



    print("Bot Rodando!")
    application.run_polling()