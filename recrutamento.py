import discord
from discord.ext import commands
from discord import app_commands
import random

# Modal (Formulário) que abre quando o utilizador clica em "Candidatar-me"
class RecrutamentoModal(discord.ui.Modal, title="Formulário de Recrutamento Staff"):
    idade = discord.ui.TextInput(
        label="Idade",
        placeholder="Quantos anos tens?",
        max_length=3
    )
    cargo = discord.ui.TextInput(
        label="Cargo Pretendido",
        placeholder="Ex: Moderador, Helper, etc.",
        max_length=50
    )
    experiencia = discord.ui.TextInput(
        label="Experiência Prévia",
        placeholder="Já foste staff noutros servidores? Qual?",
        style=discord.TextStyle.paragraph,
        max_length=300
    )
    disponibilidade = discord.ui.TextInput(
        label="Disponibilidade",
        placeholder="Quantas horas por dia/semana podes dedicar?",
        max_length=100
    )
    motivo = discord.ui.TextInput(
        label="Motivo da Candidatura",
        placeholder="Porque queres entrar para a staff da GTR e-Sports?",
        style=discord.TextStyle.paragraph,
        max_length=500
    )

    async def on_submit(self, interaction: discord.Interaction):
        canal_analise = discord.utils.get(interaction.guild.text_channels, name="🛡️-recrutamento-staff-análise-da-staff")
        
        if not canal_analise:
            await interaction.response.send_message("❌ O canal de análise `🛡️-recrutamento-staff-análise-da-staff` não foi encontrado!", ephemeral=True)
            return

        ticket_id = f"#STAFF-{random.randint(100, 999)}"
        user = interaction.user

        # Calcula o tempo de criação da conta e de entrada no servidor de forma simples
        conta_criada = f"<t:{int(user.created_at.timestamp())}:R>"
        no_servidor = f"<t:{int(user.joined_at.timestamp())}:R>" if user.joined_at else "Desconhecido"

        embed = discord.Embed(
            title=f"🛡️ CANDIDATURA PARA A STAFF • {ticket_id}",
            description="**Estado Atual:** 🟡 EM ANÁLISE\n------------------------------------------------------------",
            color=discord.Color.yellow()
        )
        embed.set_thumbnail(url=user.display_avatar.url)
        
        embed.add_field(
            name="👤 Candidato / Responsável",
            value=f"• **Utilizador:** {user.mention} (`{user}`)\n• **ID:** `{user.id}`\n• **Conta criada:** {conta_criada}\n• **No servidor:** {no_servidor}",
            inline=False
        )
        
        embed.add_field(name="📌 Idade", value=f"```\n{self.idade.value}\n```", inline=False)
        embed.add_field(name="📌 Cargo Pretendido", value=f"```\n{self.cargo.value}\n```", inline=False)
        embed.add_field(name="📌 Experiência Prévia", value=f"```\n{self.experiencia.value}\n```", inline=False)
        embed.add_field(name="📌 Disponibilidade", value=f"```\n{self.disponibilidade.value}\n```", inline=False)
        embed.add_field(name="📌 Motivo da Candidatura", value=f"```\n{self.motivo.value}\n```", inline=False)
        
        embed.set_footer(text=f"GTR e-Sports • Sistema de Candidaturas • {ticket_id}")

        await canal_analise.send(content="@here", embed=embed, view=AprovacaoView(user.id))
        await interaction.response.send_message("✅ A tua candidatura foi enviada com sucesso para a staff!", ephemeral=True)


# Vista com os três botões (Aprovar, Rejeitar, Em Análise)
class AprovacaoView(discord.ui.View):
    def __init__(self, candidato_id: int):
        super().__init__(timeout=None)
        self.candidato_id = candidato_id

    @discord.ui.button(label="Aprovar", style=discord.ButtonStyle.success, emoji="✅", custom_id="aprovar_staff")
    async def aprovar(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        candidato = guild.get_member(self.candidato_id)
        embed = interaction.message.embeds[0]

        embed.color = discord.Color.green()
        embed.description = f"**Estado Atual:** 🟢 APROVADA\n------------------------------------------------------------"
        
        # Adiciona a secção de Decisão da Staff no Embed
        embed.add_field(
            name="⚖️ Decisão da Staff",
            value=f"• **Responsável:** {interaction.user.mention}\n• **Resultado:** Candidatura Aprovada",
            inline=False
        )

        await interaction.message.edit(embed=embed, view=None)
        await interaction.response.send_message(f"✅ Candidatura aprovada por {interaction.user.mention}!", ephemeral=False)

        if candidato:
            try:
                await candidato.send("🎉 Parabéns! A tua candidatura para a **Staff da GTR e-Sports** foi **aprovada**!")
            except Exception:
                pass

    @discord.ui.button(label="Rejeitar", style=discord.ButtonStyle.danger, emoji="❌", custom_id="rejeitar_staff")
    async def rejeitar(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        candidato = guild.get_member(self.candidato_id)
        embed = interaction.message.embeds[0]

        embed.color = discord.Color.red()
        embed.description = f"**Estado Atual:** 🔴 REJEITADA\n------------------------------------------------------------"
        
        embed.add_field(
            name="⚖️ Decisão da Staff",
            value=f"• **Responsável:** {interaction.user.mention}\n• **Resultado:** Candidatura Recusada",
            inline=False
        )

        await interaction.message.edit(embed=embed, view=None)
        await interaction.response.send_message(f"❌ Candidatura rejeitada por {interaction.user.mention}.", ephemeral=False)

        if candidato:
            try:
                await candidato.send("ℹ️ Infelizmente, a tua candidatura para a **Staff da GTR e-Sports** foi **recusada** desta vez.")
            except Exception:
                pass

    @discord.ui.button(label="Em Análise", style=discord.ButtonStyle.secondary, emoji="🟡", custom_id="analise_staff")
    async def em_analise(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.yellow()
        embed.description = f"**Estado Atual:** 🟡 EM ANÁLISE (Revisão em curso)\n------------------------------------------------------------"

        await interaction.message.edit(embed=embed)
        await interaction.response.send_message(f"🔄 Candidatura marcada como **Em Análise** por {interaction.user.mention}.", ephemeral=True)


class RecrutamentoPainelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Candidatar-me", style=discord.ButtonStyle.primary, emoji="🛡️", custom_id="abrir_modal_staff")
    async def candidatar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(RecrutamentoModal())


class Recrutamento(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="recrutamento-staff", description="Envia o painel de recrutamento para a staff (Apenas para o Dono)")
    async def recrutamento_staff(self, interaction: discord.Interaction):
        if interaction.user != interaction.guild.owner:
            await interaction.response.send_message("❌ Apenas o dono do servidor pode usar este comando!", ephemeral=True)
            return

        embed = discord.Embed(
            title="🛡️ RECRUTAMENTO STAFF — GTR E-SPORTS",
            description=(
                "**Queres fazer parte da Staff da GTR e-Sports?**\n\n"
                "Estamos à procura de pessoas responsáveis, ativas e capazes de contribuir para o crescimento da nossa comunidade.\n\n"
                "Clica no botão abaixo para abrir o teu formulário de candidatura.\n\n"
                "📋 **Informações necessárias**\n"
                "• Idade\n"
                "• Cargo Pretendido\n"
                "• Experiência Prévia\n"
                "• Disponibilidade\n"
                "• Motivo da Candidatura"
            ),
            color=discord.Color.dark_embed()
        )
        embed.set_footer(text="GTR e-Sports • Staff")

        await interaction.channel.send(embed=embed, view=RecrutamentoPainelView())
        await interaction.response.send_message("✅ Painel de recrutamento staff enviado com sucesso!", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Recrutamento(bot))