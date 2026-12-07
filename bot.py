import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do ficheiro .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

class GTRBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()  # Ativa todos os intents necessários para membros, mensagens e moderação
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # 1. Regista a FilaView de forma persistente para os botões do Mans nunca expirarem após restarts
        from cogs.mans import FilaView
        self.add_view(FilaView())
        print("🔗 FilaView registada de forma persistente.")

        # 2. Carrega automaticamente todos os cogs da pasta 'cogs'
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py"):
                cog_name = filename[:-3]
                try:
                    await self.load_extension(f"cogs.{cog_name}")
                    print(f"📦 Cog carregado com sucesso: {cog_name}")
                except Exception as e:
                    print(f"❌ Erro ao carregar o cog {cog_name}: {e}")

        # 3. Sincroniza os comandos de slash (app_commands) com o Discord
        try:
            synced = await self.tree.sync()
            print(f"🔄 Sincronizados {len(synced)} comandos slash.")
        except Exception as e:
            print(f"❌ Erro ao sincronizar comandos: {e}")

    async def on_ready(self):
        print(f"----------------------------------------")
        print(f" Bot ligado com sucesso como: {self.user}")
        print(f" ID do Bot: {self.user.id}")
        print(f" Servidor GTR e-Sports pronto e operacional!")
        print(f"----------------------------------------")
        
        # Define o estado/atividade do bot
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.playing, 
                name="GTR e-Sports • 🏎️"
            )
        )

# Instancia e arranca o bot
bot = GTRBot()

if __name__ == "__main__":
    if not TOKEN:
        print("❌ ERRO: O token do bot não foi encontrado no ficheiro .env!")
    else:
        bot.run(TOKEN)