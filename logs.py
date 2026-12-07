import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timezone

class LogsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Dicionário para guardar o canal de logs por servidor: { guild_id: channel_id }
        self.canais_log = {}

    @app_commands.command(name="setup_logs", description="Define o canal atual para receber todos os logs das partidas de Mans.")
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_logs(self, interaction: discord.Interaction, canal: discord.TextChannel):
        await interaction.response.defer(ephemeral=True)
        self.canais_log[interaction.guild.id] = canal.id
        await interaction.followup.send(f"✅ Canal de logs configurado com sucesso para {canal.mention}!", ephemeral=True)

    async def registrar_log(self, guild: discord.Guild, titulo: str, descricao: str, cor: discord.Color):
        """Função universal chamada pelos outros cogs para enviar um registo formatado para o canal de logs."""
        canal_id = self.canais_log.get(guild.id)
        if not canal_id:
            return

        canal = guild.get_channel(canal_id)
        if canal:
            embed = discord.Embed(
                title=titulo,
                description=descricao,
                color=cor,
                timestamp=datetime.now(timezone.utc)
            )
            embed.set_footer(text="GTR e-Sports • Sistema de Logs")
            try:
                await canal.send(embed=embed)
            except Exception as e:
                print(f"[ERRO LOGS] Não foi possível enviar a mensagem para o canal: {e}")

async def setup(bot):
    await bot.add_cog(LogsCog(bot))