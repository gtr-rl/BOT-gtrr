import discord
from discord.ext import commands
import os

class BoasVindas(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        # IDs dos canais fornecidos
        self.CANAL_REGRAS_ID = 1491409979985494141
        self.CANAL_TEAM_ID = 1552365229306937415
        self.CANAL_STAFF_ID = 1552415868175126588
        self.CANAL_CHAT_ID = 1494091383898767571

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        canal = discord.utils.get(member.guild.text_channels, name="🚪・boas-vindas")
        
        if canal:
            embed = discord.Embed(
                title="🏎️・BEM-VINDO(A) À GTR E-SPORTS!",
                description=(
                    f"👋 Bem-vindo(a), {member.mention}! 🇵🇹\n"
                    "Estamos felizes por te receber na nossa comunidade!\n\n"
                    f"📜 Lê as <#{self.CANAL_REGRAS_ID}>\n"
                    f"🏆 <#{self.CANAL_TEAM_ID}>・Recrutamento Team\n"
                    f"👥 <#{self.CANAL_STAFF_ID}>・Recrutamento Staff\n"
                    f"💬 <#{self.CANAL_CHAT_ID}>・Chat Geral\n\n"
                    "🔥 Diverte-te, conhece novos jogadores e faz parte da GTR!\n"
                    "Boa estadia! ❤️"
                ),
                color=discord.Color.red()
            )
            
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.set_footer(text=f"GTR e-Sports • Membro #{len(member.guild.members)}")

            caminho_imagem = "welcome.png"
            if os.path.exists(caminho_imagem):
                file = discord.File(caminho_imagem, filename="welcome.png")
                embed.set_image(url="attachment://welcome.png")
                await canal.send(content=f"Boas-vindas {member.mention}!", embed=embed, file=file)
            else:
                await canal.send(content=f"Boas-vindas {member.mention}!", embed=embed)

        cargo = discord.utils.get(member.guild.roles, name="Membro")
        if cargo:
            try:
                await member.add_roles(cargo)
            except Exception as e:
                print(f"Erro ao atribuir cargo automático: {e}")

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        # Procura o canal de despedidas pelo nome exato
        canal = discord.utils.get(member.guild.text_channels, name="👋・despedidas")
        
        if canal:
            embed = discord.Embed(
                title="📤・MEMBRO SAIU DA COMUNIDADE",
                description=(
                    f"O(A) utilizador(a) **{member.name}** decidiu abandonar o servidor.\n\n"
                    f"Esperamos ver-te novamente em breve na GTR e-Sports! 🏁"
                ),
                color=discord.Color.dark_red()
            )
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.set_footer(text=f"GTR e-Sports • Membros atuais: {len(member.guild.members)}")

            await canal.send(embed=embed)

async def setup(bot):
    await bot.add_cog(BoasVindas(bot))