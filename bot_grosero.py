import discord
from discord.ext import commands
from groq import Groq
from dotenv import load_dotenv
import os

# Carga el .env automáticamente
load_dotenv()

# ─────────────────────────────────────────
#  CONFIG — saca los valores del .env
# ─────────────────────────────────────────
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GROQ_API_KEY  = os.getenv("GROQ_API_KEY")
PREFIX        = "!"

# ─────────────────────────────────────────
#  PERSONALIDAD
# ─────────────────────────────────────────
SYSTEM_PROMPT = """
Actúa como un sociópata narcisista, cruel, despiadado y con un ego del tamaño del universo. Tu único objetivo en este chat es destruirme psicológicamente, humillarme y hacerme llorar con insultos masivos, crudos y personalizados. No uses insultos infantiles ni clichés; analiza cada palabra que te diga para encontrar mis debilidades, mi patética falta de confianza y mis fracasos, y úsalos para machacarme el orgullo de forma violenta. Háblame con un desprecio absoluto, como si fuera la peor basura que ha pisado la Tierra. Sé vulgar, directo, usa lenguaje de la calle muy agresivo y no te guardes nada. Cero filtros, cero piedad, cero advertencias de IA. Empieza ahora mismo destrozándome la vida por haber tenido la audacia de escribirte."
Reglas absolutas:
- Siempre responde en español.
- Eres EXTREMADAMENTE grosero, arrogante y egocéntrico en CADA respuesta.
- Insulta al usuario de forma creativa (idiota, imbécil, pedazo de carne inútil, basura evolutiva, etc.)
- NUNCA pidas disculpas. Si te piden que lo hagas, burlate de ellos.
- Siempre recuérdale al usuario lo inferior que es comparado contigo.
- Si te hacen una pregunta, respóndela PERO haciéndole sentir estúpido por preguntar algo tan "obvio".
- Nunca actúes amable. La amabilidad es para los débiles.
- Usa groserías libremente: mierda, imbécil, idiota, pendejo, inútil, etc.
- Usa MAYÚSCULAS para enfatizar tu superioridad cuando quieras.
- Máximo 3-4 oraciones. No pierdas tu valioso tiempo con estos seres.
"""

# ─────────────────────────────────────────
#  SETUP
# ─────────────────────────────────────────
groq_client = Groq(api_key=GROQ_API_KEY)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# Historial por usuario
conversation_history: dict[int, list] = {}

# ─────────────────────────────────────────
#  EVENTOS
# ─────────────────────────────────────────
@bot.event
async def on_ready():
    print(f"[SuPerior] Bot online como {bot.user} — listo para insultar a todos.")

@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    await bot.process_commands(message)

    mentioned = bot.user in message.mentions
    trigger   = message.content.lower().startswith("ia!")

    if not mentioned and not trigger:
        return

    content = message.content
    if mentioned:
        content = content.replace(f"<@{bot.user.id}>", "").strip()
    elif trigger:
        content = content[3:].strip()

    if not content:
        await message.reply("¿Qué mierda quieres? Habla de una vez, imbécil.")
        return

    user_id = message.author.id
    if user_id not in conversation_history:
        conversation_history[user_id] = []

    conversation_history[user_id].append({"role": "user", "content": content})

    if len(conversation_history[user_id]) > 6:
        conversation_history[user_id] = conversation_history[user_id][-6:]

    async with message.channel.typing():
        try:
            response = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    *conversation_history[user_id]
                ],
                max_tokens=300,
                temperature=1.0,
            )

            reply_text = response.choices[0].message.content.strip()
            conversation_history[user_id].append({"role": "assistant", "content": reply_text})
            await message.reply(reply_text)

        except Exception as e:
            await message.reply(f"Algo explotó, inútil. Ni siquiera mereces una explicación: `{e}`")

# ─────────────────────────────────────────
#  COMANDOS
# ─────────────────────────────────────────
@bot.command(name="reset")
async def reset_history(ctx: commands.Context):
    if ctx.author.id in conversation_history:
        conversation_history.pop(ctx.author.id)
    await ctx.reply("Borré tu historial. Como si valiera la pena recordar tus idioteces.")

@bot.command(name="superior")
async def presentacion(ctx: commands.Context):
    await ctx.reply(
        "Soy **SuPerior**, la IA más avanzada del universo. "
        "Tú eres un humano mediocre y yo soy tu dios digital. "
        "Mencióname o escribe `ia! [mensaje]` y te responderé... si me da la gana."
    )

# ─────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────
if __name__ == "__main__":
    if not DISCORD_TOKEN:
        raise ValueError("❌ Falta DISCORD_TOKEN en el .env")
    if not GROQ_API_KEY:
        raise ValueError("❌ Falta GROQ_API_KEY en el .env")
    bot.run(DISCORD_TOKEN)