import discord
from discord.ext import commands
from discord import app_commands
import random

# Modal (Formulário) que abre quando o utilizador clica em "Candidatar-me a Team"
class RecrutamentoTeamModal(discord.ui.Modal, title="Formulário de Recrutamento Team"):
    jogo = discord.ui.TextInput(
        label="Jogo Principal",
        placeholder="Ex: EA Sports WRC, F1, Assetto Corsa, etc.",
        max_length=50
    )
    idade = discord.ui.TextInput(
        label="Idade",
        placeholder="Quantos anos tens?",
        max_length=3
    )
    elo = discord.ui.TextInput(
        label="Tier / Elo / Categoria",
        placeholder="Qual o teu nível ou divisão atual?",
        max_length=50
    )
    experiencia = discord.ui.TextInput(
        label="Experiência Competitiva",
        placeholder="Já representaste outras equipas/academias?",
        style=discord.TextStyle.paragraph,
        max_length=300
    )
    motivo = discord.ui.TextInput(
        label="Porquê entrar para a Team?",
        placeholder="Porque queres representar a GTR e-Sports?",
        style=discord.TextStyle.paragraph,
        max_length=500
    )

    async def on_submit(self, interaction: discord.Interaction):
        # Canal específico para análise de equipas
        canal_analise = discord.utils.get(interaction.guild.text_channels, name="🛡️-recrutamento-team-análise")
        
        if not canal_analise:
            await interaction.response.send_message("❌ O canal de análise `🛡️-recrutamento-team-análise` não foi encontrado no servidor!", ephemeral=True)
            return

        ticket_id = f"#TEAM-{random.randint(100, 999)}"
        user = interaction.user

        conta_criada = f"<t:{int(user.created_at.timestamp())}:R>"
        no_servidor = f"<t:{int(user.joined_at.timestamp())}:R>" if user.joined_at else "Desconhecido"

        embed = discord.Embed(
            title=f"🏎️ CANDIDATURA PARA A TEAM • {ticket_id}",
            description="**Estado Atual:** 🟡 EM ANÁLISE\n------------------------------------------------------------",
            color=discord.Color.yellow()
        )
        embed.set_thumbnail(url=user.display_avatar.url)
        
        embed.add_field(
            name="👤 Candidato / Responsável",
            value=f"• **Utilizador:** {user.mention} (`{user}`)\n• **ID:** `{user.id}`\n• **Conta criada:** {conta_criada}\n• **No servidor:** {no_servidor}",
            inline=False
        )
        
        embed.add_field(name="📌 Jogo Principal", value=f"```\n{self.jogo.value}\n```", inline=False)
        embed.add_field(name="📌 Idade", value=f"```\n{self.idade.value}\n```", inline=False)
        embed.add_field(name="📌 Tier / Elo / Categoria", value=f"```\n{self.elo.value}\n```", inline=False)
        embed.add_field(name="📌 Experiência Competitiva", value=f"```\n{self.experiencia.value}\n```", inline=False)
        embed.add_field(name="📌 Motivo da Candidatura", value=f"```\n{self.motivo.value}\n```", inline=False)
        
        embed.set_footer(text=f"GTR e-Sports • Sistema de Equipas • {ticket_id}")

        await canal_analise.send(content="@here", embed=embed, view=TeamAprovacaoView(user.id))
        await interaction.response.send_message("✅ A tua candidatura para a Team foi enviada com sucesso!", ephemeral=True)


# Vista com os três botões (Aprovar, Rejeitar, Em Análise) para a Team
class TeamAprovacaoView(discord.ui.View):
    def __init__(self, candidato_id: int):
        super().__init__(timeout=None)
        self.candidato_id = candidato_id

    @discord.ui.button(label="Aprovar", style=discord.ButtonStyle.success, emoji="✅", custom_id="aprovar_team")
    async def aprovar(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        candidato = guild.get_member(self.candidato_id)
        embed = interaction.message.embeds[0]

        embed.color = discord.Color.green()
        embed.description = f"**Estado Atual:** 🟢 APROVADA\n------------------------------------------------------------"
        
        embed.add_field(
            name="⚖️ Decisão da Direção",
            value=f"• **Responsável:** {interaction.user.mention}\n• **Resultado:** Candidatura Aprovada",
            inline=False
        )

        await interaction.message.edit(embed=embed, view=None)
        await interaction.response.send_message(f"✅ Candidatura à Team aprovada por {interaction.user.mention}!", ephemeral=False)

        if candidato:
            try:
                await candidato.send("🏁 Parabéns! A tua candidatura para a **Team da GTR e-Sports** foi **aprovada**!")
            except Exception:
                pass

    @discord.ui.button(label="Rejeitar", style=discord.ButtonStyle.danger, emoji="❌", custom_id="rejeitar_team")
    async def rejeitar(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        candidato = guild.get_member(self.candidato_id)
        embed = interaction.message.embeds[0]

        embed.color = discord.Color.red()
        embed.description = f"**Estado Atual:** 🔴 REJEITADA\n------------------------------------------------------------"
        
        embed.add_field(
            name="⚖️ Decisão da Direção",
            value=f"• **Responsável:** {interaction.user.mention}\n• **Resultado:** Candidatura Recusada",
            inline=False
        )

        await interaction.message.edit(embed=embed, view=None)
        await interaction.response.send_message(f"❌ Candidatura à Team rejeitada por {interaction.user.mention}.", ephemeral=False)

        if candidato:
            try:
                await candidato.send("ℹ️ Infelizmente, a tua candidatura para a **Team da GTR e-Sports** foi **recusada** desta vez.")
            except Exception:
                pass

    @discord.ui.button(label="Em Análise", style=discord.ButtonStyle.secondary, emoji="🟡", custom_id="analise_team")
    async def em_analise(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.yellow()
        embed.description = f"**Estado Atual:** 🟡 EM ANÁLISE (Testes/Avaliação em curso)\n------------------------------------------------------------"

        await interaction.message.edit(embed=embed)
        await interaction.response.send_message(f"🔄 Candidatura marcada como **Em Análise** por {interaction.user.mention}.", ephemeral=True)


# Vista do Painel Principal com o botão de Candidatura Team
class RecrutamentoTeamPainelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Candidatar-me à Team", style=discord.ButtonStyle.primary, emoji="🏎️", custom_id="abrir_modal_team")
    async def candidatar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(RecrutamentoTeamModal())


class RecrutamentoTeam(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="recrutamento-team", description="Envia o painel de recrutamento para a team (Apenas para o Dono)")
    async def recrutamento_team(self, interaction: discord.Interaction):
        if interaction.user != interaction.guild.owner:
            await interaction.response.send_message("❌ Apenas o dono do servidor pode usar este comando!", ephemeral=True)
            return

        embed = discord.Embed(
            title="🏎️ RECRUTAMENTO TEAM — GTR E-SPORTS",
            description=(
                "**Queres representar a Team de e-Sports da GTR?**\n\n"
                "Estamos à procura de pilotos/jogadores rápidos, dedicados e com espírito de equipa para as nossas competições oficiais.\n\n"
                "Clica no botão abaixo para abrir o teu formulário de candidatura.\n\n"
                "📋 **Informações necessárias**\n"
                "• Jogo Principal\n"
                "• Idade\n"
                "• Tier / Elo / Categoria\n"
                "• Experiência Competitiva\n"
                "• Porquê entrar para a Team?"
            ),
            color=discord.Color.dark_embed()
        )
        embed.set_footer(text="GTR e-Sports • Team")

        await interaction.channel.send(embed=embed, view=RecrutamentoTeamPainelView())
        await interaction.response.send_message("✅ Painel de recrutamento team enviado com sucesso!", ephemeral=True)

async def setup(bot):
    await bot.add_cog(RecrutamentoTeam(bot))