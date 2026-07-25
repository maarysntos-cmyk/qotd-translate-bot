import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
from deep_translator import GoogleTranslator

from flask import Flask
from threading import Thread


# ==========================
# KEEP ALIVE PARA O RENDER
# ==========================

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot online!"

def run():
    port = int(os.environ.get("PORT", 10000))
    app.run(
        host="0.0.0.0",
        port=port
    )

def keep_alive():
    thread = Thread(target=run)
    thread.start()



# ==========================
# CONFIGURAÇÃO DO BOT
# ==========================

load_dotenv()

TOKEN = os.getenv("TOKEN")


# ID do bot QOTD
QOTD_BOT_ID = 713586207119900693



# Configuração dos servidores
SERVIDORES = {

    "servidor_1": {
        "original": 1530313089826947113,
        "portugues": 1530313164246356098,
        "espanhol": 1530313222081745037
    },


    "servidor_2": {
        "original": 1458222313525870719,
        "portugues": 1527038488774578250,
        "espanhol": 1470469400409800755
    }

}



# ==========================
# DISCORD
# ==========================

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True


bot = commands.Bot(
    command_prefix="!",
    intents=intents
)



@bot.event
async def on_ready():

    print(
        f"Bot conectado como {bot.user}"
    )



# ==========================
# TRADUÇÃO
# ==========================

async def traduzir(texto, idioma):

    if not texto:
        return ""

    try:

        traducao = GoogleTranslator(
            source="auto",
            target=idioma
        ).translate(texto)

        return traducao


    except Exception as e:

        print(
            "Erro na tradução:",
            e
        )

        return texto



# ==========================
# EMBED
# ==========================

def criar_embed(original, titulo, descricao):

    embed = discord.Embed(
        title=titulo,
        description=descricao,
        color=original.color.value if original.color else 0
    )


    if original.image:

        embed.set_image(
            url=original.image.url
        )


    if original.thumbnail:

        embed.set_thumbnail(
            url=original.thumbnail.url
        )


    if original.author:

        embed.set_author(
            name=original.author.name,
            icon_url=original.author.icon_url
        )


    if original.footer:

        embed.set_footer(
            text=original.footer.text
        )


    return embed



# ==========================
# RECEBER QOTD
# ==========================

@bot.event
async def on_message(message):


    if message.author == bot.user:
        return



    if message.author.id != QOTD_BOT_ID:
        return



    for servidor in SERVIDORES.values():


        if message.channel.id == servidor["original"]:


            if not message.embeds:
                return



            original = message.embeds[0]


            titulo = original.title or ""

            descricao = original.description or ""



            # PORTUGUÊS

            canal_pt = bot.get_channel(
                servidor["portugues"]
            )


            if canal_pt:

                titulo_pt = await traduzir(
                    titulo,
                    "pt"
                )

                descricao_pt = await traduzir(
                    descricao,
                    "pt"
                )


                await canal_pt.send(
                    embed=criar_embed(
                        original,
                        titulo_pt,
                        descricao_pt
                    )
                )



            # ESPANHOL

            canal_es = bot.get_channel(
                servidor["espanhol"]
            )


            if canal_es:

                titulo_es = await traduzir(
                    titulo,
                    "es"
                )

                descricao_es = await traduzir(
                    descricao,
                    "es"
                )


                await canal_es.send(
                    embed=criar_embed(
                        original,
                        titulo_es,
                        descricao_es
                    )
                )



            print(
                "QOTD traduzido com sucesso!"
            )



    await bot.process_commands(message)



# ==========================
# INICIAR
# ==========================

keep_alive()

bot.run(TOKEN)
