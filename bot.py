import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
from deep_translator import GoogleTranslator

load_dotenv()

TOKEN = os.getenv("TOKEN")


# ID do bot QOTD
QOTD_BOT_ID = 713586207119900693


# Configuração dos servidores
SERVIDORES = {

    # Servidor 1
    "servidor_1": {
        "original": 1530313089826947113,
        "portugues": 1530313164246356098,
        "espanhol": 1530313222081745037
    },

    # Servidor 2
    "servidor_2": {
        "original": 1458222313525870719,
        "portugues": 1527038488774578250,
        "espanhol": 1470469400409800755
    }

}


intents = discord.Intents.default()
intents.message_content = True
intents.messages = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")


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
        print("Erro na tradução:", e)
        return texto



def criar_embed(original, titulo, descricao):

    embed = discord.Embed(
        title=titulo,
        description=descricao,
        color=original.color.value if original.color else 0
    )


    # Imagem principal
    if original.image:
        embed.set_image(
            url=original.image.url
        )


    # Thumbnail
    if original.thumbnail:
        embed.set_thumbnail(
            url=original.thumbnail.url
        )


    # Autor
    if original.author:
        embed.set_author(
            name=original.author.name,
            icon_url=original.author.icon_url
        )


    # Rodapé
    if original.footer:
        embed.set_footer(
            text=original.footer.text
        )


    return embed



@bot.event
async def on_message(message):

    # Ignora mensagens do próprio bot
    if message.author == bot.user:
        return


    # Aceita somente o bot QOTD
    if message.author.id != QOTD_BOT_ID:
        return


    # Procura se a mensagem veio de algum canal configurado
    for servidor in SERVIDORES.values():

        if message.channel.id == servidor["original"]:


            # Só trabalha com embeds
            if not message.embeds:
                return


            original = message.embeds[0]

            titulo = original.title or ""
            descricao = original.description or ""



            # Português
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



            # Espanhol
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


            print("QOTD traduzido com sucesso!")


    await bot.process_commands(message)



bot.run(TOKEN)