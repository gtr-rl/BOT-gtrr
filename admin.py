import discord
from discord import app_commands
from discord.ext import commands

class AdminTools(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="mensagem", description="Faz com que o bot envie uma mensagem personalizada para o canal.")
    @app_commands.describe(
        texto="O conteúdo da mensagem que o bot vai enviar",
        canal="O canal onde a mensagem será enviada (opcional, por omissão envia no atual)"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def mensagem(self, interaction: discord.Interaction, texto: str, canal: discord.TextChannel = None):
        # Define o canal de destino (se não escolheres nenhum, usa o canal atual)
        destino = canal or interaction.channel
        
        try:
            # Envia a mensagem escolhida
            await destino.send(texto)
            
            # Confirma de forma privada (ephemeral) a ti que foi enviada com sucesso
            await interaction.response.send_message(f"✅ Mensagem enviada com sucesso para {destino.mention}!", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"❌ Ocorreu um erro ao enviar a mensagem: {e}", ephemeral=True)

    # Tratamento de erro caso quem use o comando não seja Administrador
    @mensagem.error
    async def mensagem_error(self, interaction: discord.Interaction, error):
        if isinstance(error, app_commands.errors.MissingPermissions):
            await interaction.response.send_message("❌ Não tens permissões de Administrador para usar este comando!", ephemeral=True)
        else:
            await interaction.response.send_message(f"❌ Ocorreu um erro: {error}", ephemeral=True)

async def setup(bot):
    await bot.add_cog(AdminTools(bot))