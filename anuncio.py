import discord
from discord import app_commands
from discord.ext import commands

class AnuncioCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="anuncio", description="Cria e envia um anúncio estruturado e profissional.")
    @app_commands.describe(
        canal="Canal onde o anúncio será publicado",
        titulo="Título principal do anúncio",
        intro="Parágrafo inicial ou introdução do comunicado",
        topico1_titulo="Título da primeira secção (Ex: O que vai mudar)",
        topico1_texto="Texto da primeira secção",
        topico2_titulo="Título da segunda secção (Ex: O nosso objetivo)",
        topico2_texto="Texto da segunda secção",
        cor="Cor de destaque do anúncio",
        mencionar="Mencionar todos (@everyone) ou utilizadores ativos (@here)"
    )
    @app_commands.choices(cor=[
        app_commands.Choice(name="Azul Discord (Padrão)", value="azul"),
        app_commands.Choice(name="Verde Sucesso", value="verde"),
        app_commands.Choice(name="Dourado / Destaque", value="dourado"),
        app_commands.Choice(name="Vermelho Urgente", value="vermelho"),
        app_commands.Choice(name="Roxo Especial", value="roxo"),
    ], mencionar=[
        app_commands.Choice(name="Sem Menção", value="nenhum"),
        app_commands.Choice(name="@everyone (Todos)", value="everyone"),
        app_commands.Choice(name="@here (Online)", value="here"),
    ])
    @app_commands.checks.has_permissions(manage_channels=True)
    async def anuncio(
        self, 
        interaction: discord.Interaction, 
        canal: discord.TextChannel, 
        titulo: str, 
        intro: str,
        topico1_titulo: str,
        topico1_texto: str,
        topico2_titulo: str = "",
        topico2_texto: str = "",
        cor: str = "azul", 
        mencionar: str = "nenhum"
    ):
        await interaction.response.defer(ephemeral=True)

        cores_dict = {
            "azul": discord.Color.blurple(),
            "verde": discord.Color.green(),
            "dourado": discord.Color.gold(),
            "vermelho": discord.Color.red(),
            "roxo": discord.Color.purple()
        }
        
        embed_color = cores_dict.get(cor, discord.Color.blurple())

        # Criar o Embed com uma estrutura limpa baseada em blocos/campos
        embed = discord.Embed(
            title=f"📢 {titulo}",
            description=intro.replace("\\n", "\n"),
            color=embed_color
        )

        # Adicionar secções organizadas automaticamente em blocos bonitos
        if topico1_titulo and topico1_texto:
            embed.add_field(
                name=f"🚀 {topico1_titulo}", 
                value=topico1_texto.replace("\\n", "\n"), 
                inline=False
            )

        if topico2_titulo and topico2_texto:
            embed.add_field(
                name=f"🎯 {topico2_titulo}", 
                value=topico2_texto.replace("\\n", "\n"), 
                inline=False
            )

        avatar_url = interaction.user.display_avatar.url if interaction.user.display_avatar else None
        embed.set_footer(text=f"Comunicado oficial por {interaction.user.display_name}", icon_url=avatar_url)

        content_mention = ""
        if mencionar == "everyone":
            content_mention = "@everyone"
        elif mencionar == "here":
            content_mention = "@here"

        try:
            await canal.send(content=content_mention, embed=embed)
            await interaction.followup.send(f"✅ Anúncio estruturado enviado com sucesso para {canal.mention}!", ephemeral=True)
        except Exception as e:
            await interaction.followup.send(f"❌ Ocorreu um erro ao enviar o anúncio: {e}", ephemeral=True)

async def setup(bot):
    await bot.add_cog(AnuncioCog(bot))