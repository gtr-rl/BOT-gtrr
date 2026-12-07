import random
from datetime import datetime, timezone
import discord
from discord import app_commands, ui
from discord.ext import commands, tasks

# Dicionário global de estatísticas partilhado com o leaderboard
STATS_DB = {}

def registar_resultado(vencedores: list, vencidos: list, modo: str):
    """Regista vitórias e derrotas para o modo respetivo e atualiza estatísticas."""
    for player in vencedores:
        uid = player.id
        if uid not in STATS_DB:
            STATS_DB[uid] = {
                "name": player.display_name,
                "2Mans_wins": 0, "2Mans_losses": 0,
                "4Mans_wins": 0, "4Mans_losses": 0,
                "6Mans_wins": 0, "6Mans_losses": 0
            }
        STATS_DB[uid]["name"] = player.display_name
        STATS_DB[uid][f"{modo}_wins"] += 1

    for player in vencidos:
        uid = player.id
        if uid not in STATS_DB:
            STATS_DB[uid] = {
                "name": player.display_name,
                "2Mans_wins": 0, "2Mans_losses": 0,
                "4Mans_wins": 0, "4Mans_losses": 0,
                "6Mans_wins": 0, "6Mans_losses": 0
            }
        STATS_DB[uid]["name"] = player.display_name
        STATS_DB[uid][f"{modo}_losses"] += 1


class PartidaControlView(ui.View):
    def __init__(self, match_id: int, team_laranja: list, team_azul: list, modo: str, cog, mensagem_partida: discord.Message):
        super().__init__(timeout=None)
        self.match_id = match_id
        self.team_laranja = team_laranja
        self.team_azul = team_azul
        self.modo = modo
        self.cog = cog
        self.mensagem_partida = mensagem_partida
        self.participantes = team_laranja + team_azul

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user not in self.participantes:
            await interaction.response.send_message("❌ Apenas os jogadores participantes nesta partida podem interagir com estes botões!", ephemeral=True)
            return False
        return True

    async def finalizar_partida(self, interaction: discord.Interaction, mensagem_privada: str, log_titulo: str, log_desc: str, log_cor: discord.Color):
        self.cog.partida_em_andamento = False
        
        await self.cog.enviar_log_sistema(interaction.guild, log_titulo, log_desc, log_cor)

        try:
            await self.mensagem_partida.delete()
        except Exception:
            pass

        await interaction.response.send_message(mensagem_privada, ephemeral=True)
        await self.cog.atualizar_painel_fila()
        self.stop()

    @ui.button(label="Vitória Team Laranja", style=discord.ButtonStyle.primary, custom_id="btn_win_laranja", row=0)
    async def vitoria_laranja(self, interaction: discord.Interaction, button: ui.Button):
        registar_resultado(vencedores=self.team_laranja, vencidos=self.team_azul, modo=self.cog.modo_key)
        
        vencedores_str = ", ".join([p.mention for p in self.team_laranja])
        vencidos_str = ", ".join([p.mention for p in self.team_azul])
        
        titulo = f"🏆 Vitória da Team Laranja — {self.cog.modo_nome} (#{self.match_id})"
        desc = f"**Modo:** {self.cog.modo_nome}\n**Partida ID:** #{self.match_id}\n\n🟠 **Vencedores:** {vencedores_str}\n🔵 **Derrotados:** {vencidos_str}\n\n*Registado por:* {interaction.user.mention}"
        
        msg = f"🏆 **Vitória registada para a Team Laranja 🟠** na partida de {self.cog.modo_nome} #{self.match_id}!"
        await self.finalizar_partida(interaction, msg, titulo, desc, discord.Color.orange())

    @ui.button(label="Vitória Team Azul", style=discord.ButtonStyle.secondary, custom_id="btn_win_azul", row=0)
    async def vitoria_azul(self, interaction: discord.Interaction, button: ui.Button):
        registar_resultado(vencedores=self.team_azul, vencidos=self.team_laranja, modo=self.cog.modo_key)
        
        vencedores_str = ", ".join([p.mention for p in self.team_azul])
        vencidos_str = ", ".join([p.mention for p in self.team_laranja])
        
        titulo = f"🏆 Vitória da Team Azul — {self.cog.modo_nome} (#{self.match_id})"
        desc = f"**Modo:** {self.cog.modo_nome}\n**Partida ID:** #{self.match_id}\n\n🔵 **Vencedores:** {vencedores_str}\n🟠 **Derrotados:** {vencidos_str}\n\n*Registado por:* {interaction.user.mention}"
        
        msg = f"🏆 **Vitória registada para a Team Azul 🔵** na partida de {self.cog.modo_nome} #{self.match_id}!"
        await self.finalizar_partida(interaction, msg, titulo, desc, discord.Color.blue())

    @ui.button(label="Cancelar Partida", style=discord.ButtonStyle.danger, custom_id="btn_cancel_match", row=0)
    async def cancelar_partida(self, interaction: discord.Interaction, button: ui.Button):
        titulo = f"❌ Partida Cancelada — {self.cog.modo_nome} (#{self.match_id})"
        desc = f"**Modo:** {self.cog.modo_nome}\n**Partida ID:** #{self.match_id}\n\n*Cancelada por:* {interaction.user.mention}"
        
        msg = f"❌ Partida de {self.cog.modo_nome} #{self.match_id} foi cancelada."
        await self.finalizar_partida(interaction, msg, titulo, desc, discord.Color.red())


class FilaView(ui.View):
    def __init__(self, cog=None):
        super().__init__(timeout=None)  # Torna os botões persistentes após restarts
        self.cog = cog

    async def get_cog_ativo(self, interaction: discord.Interaction):
        if self.cog:
            return self.cog
        # Fallback de segurança se o bot reiniciar e perder a referência direta do self
        if interaction.message and interaction.message.embeds:
            embed = interaction.message.embeds[0]
            if embed.title:
                if "2Mans" in embed.title:
                    return interaction.client.get_cog("Mans2Cog")
                elif "4Mans" in embed.title:
                    return interaction.client.get_cog("Mans4Cog")
                elif "6Mans" in embed.title:
                    return interaction.client.get_cog("Mans6Cog")
        return None

    @ui.button(label="Entrar na Fila", style=discord.ButtonStyle.success, emoji="🚗", custom_id="btn_entrar_fila")
    async def entrar_fila(self, interaction: discord.Interaction, button: ui.Button):
        cog_ativo = await self.get_cog_ativo(interaction)
        if not cog_ativo:
            await interaction.response.send_message("❌ Erro interno: Cog da fila não encontrado.", ephemeral=True)
            return

        if cog_ativo.partida_em_andamento:
            await interaction.response.send_message("⚠️ Há uma partida em andamento, espere!", ephemeral=True)
            return

        user = interaction.user
        max_jogadores = cog_ativo.max_jogadores

        if any(item["user"] == user for item in cog_ativo.fila):
            await interaction.response.send_message("⚠️ Já estás nesta fila!", ephemeral=True)
            return

        cog_ativo.fila.append({
            "user": user,
            "joined_at": datetime.now(timezone.utc)
        })
        
        await interaction.response.send_message(f"✅ Entraste na fila de **{cog_ativo.modo_nome}** com sucesso! ({len(cog_ativo.fila)}/{max_jogadores})", ephemeral=True)
        await cog_ativo.atualizar_painel_fila()

        if len(cog_ativo.fila) >= max_jogadores:
            cog_ativo.partida_em_andamento = True
            jogadores_data = cog_ativo.fila[:max_jogadores]
            cog_ativo.fila = cog_ativo.fila[max_jogadores:]

            jogadores_partida = [item["user"] for item in jogadores_data]

            random.shuffle(jogadores_partida)
            meio = max_jogadores // 2
            team_laranja = jogadores_partida[:meio]
            team_azul = jogadores_partida[meio:]

            mencoes_laranja = ", ".join([m.mention for m in team_laranja])
            mencoes_azul = ", ".join([m.mention for m in team_azul])
            mencoes_todos = f"{mencoes_laranja} {mencoes_azul}"

            await cog_ativo.enviar_log_sistema(
                interaction.guild,
                f"🎮 Partida Iniciada — {cog_ativo.modo_nome} (#{cog_ativo.partida_count})",
                f"**🟠 Team Laranja:** {mencoes_laranja}\n**🔵 Team Azul:** {mencoes_azul}",
                discord.Color.green()
            )

            embed = discord.Embed(
                title=f"🎮 PARTIDA DE {cog_ativo.modo_nome.upper()} #{cog_ativo.partida_count} INICIADA!",
                color=discord.Color.dark_theme()
            )
            embed.add_field(name="🟠 Team Laranja", value=mencoes_laranja, inline=False)
            embed.add_field(name="🔵 Team Azul", value=mencoes_azul, inline=False)
            embed.add_field(name="Match ID (usa isto ao reportar o resultado)", value=f"`{cog_ativo.partida_count}`", inline=False)
            embed.set_footer(text="GTR e-Sports")

            if cog_ativo.painel_mensagem:
                try:
                    msg_partida = await cog_ativo.painel_mensagem.channel.send(content=mencoes_todos, embed=embed)
                    view = PartidaControlView(cog_ativo.partida_count, team_laranja, team_azul, cog_ativo.modo_key, cog_ativo, msg_partida)
                    await msg_partida.edit(view=view)
                except Exception:
                    pass

            cog_ativo.partida_count += 1
            await cog_ativo.atualizar_painel_fila()

    @ui.button(label="Sair da Fila", style=discord.ButtonStyle.danger, emoji="❌", custom_id="btn_sair_fila")
    async def sair_fila(self, interaction: discord.Interaction, button: ui.Button):
        cog_ativo = await self.get_cog_ativo(interaction)
        if not cog_ativo:
            await interaction.response.send_message("❌ Erro interno: Cog da fila não encontrado.", ephemeral=True)
            return

        user = interaction.user
        encontrado = False
        
        for item in cog_ativo.fila:
            if item["user"] == user:
                cog_ativo.fila.remove(item)
                encontrado = True
                break

        if encontrado:
            await interaction.response.send_message("✅ Saíste da fila com sucesso!", ephemeral=True)
            await cog_ativo.atualizar_painel_fila()
        else:
            await interaction.response.send_message("❌ Não estás em nenhuma fila ativa.", ephemeral=True)

    @ui.button(label="O Meu Perfil", style=discord.ButtonStyle.primary, emoji="👤", custom_id="btn_perfil_fila")
    async def meu_perfil(self, interaction: discord.Interaction, button: ui.Button):
        user = interaction.user
        uid = user.id
        stats = STATS_DB.get(uid, {
            "2Mans_wins": 0, "2Mans_losses": 0,
            "4Mans_wins": 0, "4Mans_losses": 0,
            "6Mans_wins": 0, "6Mans_losses": 0
        })
        
        w_2, l_2 = stats["2Mans_wins"], stats["2Mans_losses"]
        w_4, l_4 = stats["4Mans_wins"], stats["4Mans_losses"]
        w_6, l_6 = stats["6Mans_wins"], stats["6Mans_losses"]
        
        w_total = w_2 + w_4 + w_6
        l_total = l_2 + l_4 + l_6
        geral_total = w_total - l_total

        embed = discord.Embed(
            title=f"👤 Perfil Competitivo — {user.display_name}",
            color=discord.Color.blurple()
        )
        embed.add_field(
            name="📊 Estatísticas Gerais (Wins - Losses)", 
            value=f"🏆 **Geral:** {geral_total} ({w_total}W / {l_total}L)", 
            inline=False
        )
        embed.add_field(name="⚡ 6Mans", value=f"🏆 **{w_6 - l_6}** ({w_6}W / {l_6}L)", inline=True)
        embed.add_field(name="🔥 4Mans", value=f"🏆 **{w_4 - l_4}** ({w_4}W / {l_4}L)", inline=True)
        embed.add_field(name="⚔️ 2Mans (1v1)", value=f"🏆 **{w_2 - l_2}** ({w_2}W / {l_2}L)", inline=True)
        
        avatar_url = user.display_avatar.url if user.display_avatar else None
        embed.set_footer(text="GTR e-Sports • Perfil Oficial", icon_url=avatar_url)
        await interaction.response.send_message(embed=embed, ephemeral=True)


class MansBaseCog(commands.Cog):
    def __init__(self, bot, modo_key):
        self.bot = bot
        self.modo_key = modo_key
        
        if modo_key == "2Mans":
            self.modo_nome = "2Mans (1v1)"
            self.max_jogadores = 2
        elif modo_key == "4Mans":
            self.modo_nome = "4Mans (2v2)"
            self.max_jogadores = 4
        else:
            self.modo_nome = "6Mans (3v3)"
            self.max_jogadores = 6

        self.fila = []
        self.partida_em_andamento = False
        self.partida_count = 1
        self.painel_mensagem = None
        self.verificar_timeouts.start()

    def cog_unload(self):
        self.verificar_timeouts.cancel()

    async def enviar_log_sistema(self, guild: discord.Guild, titulo: str, descricao: str, cor: discord.Color):
        logs_cog = self.bot.get_cog("LogsCog")
        if logs_cog:
            await logs_cog.registrar_log(guild, titulo, descricao, cor)

    @tasks.loop(minutes=1)
    async def verificar_timeouts(self):
        if not self.fila:
            return

        agora = datetime.now(timezone.utc)
        removidos = []

        for item in list(self.fila):
            tempo_decorrido = (agora - item["joined_at"]).total_seconds()
            if tempo_decorrido >= 3600:
                self.fila.remove(item)
                removidos.append(item["user"])

        if removidos:
            await self.atualizar_painel_fila()
            for user in removidos:
                if self.painel_mensagem and self.painel_mensagem.guild:
                    await self.enviar_log_sistema(
                        self.painel_mensagem.guild,
                        f"⏰ Timeout de Fila — {self.modo_nome}",
                        f"O jogador {user.mention} foi removido por inatividade (1 hora na fila).",
                        discord.Color.gold()
                    )
                if self.painel_mensagem:
                    try:
                        await self.painel_mensagem.channel.send(
                            f"⏰ {user.mention}, foste removido automaticamente da fila de **{self.modo_nome}** por passar de 1 hora sem iniciar partida."
                        )
                    except Exception:
                        pass

    @verificar_timeouts.before_loop
    async def antes_verificar_timeouts(self):
        await self.bot.wait_until_ready()

    def criar_embed_painel(self):
        estado_texto = "🔴 Partida em Andamento" if self.partida_em_andamento else "🟢 Fila Aberta"
        
        lista_espera_str = "Nenhum jogador na fila."
        if self.fila:
            linhas = []
            for idx, item in enumerate(self.fila, start=1):
                p = item["user"]
                linhas.append(f"{idx}. {p.mention} ({p.display_name})")
            lista_espera_str = "\n".join(linhas)

        embed = discord.Embed(
            title=f"⚔️ {self.modo_nome}",
            description=(
                f"GTR e-Sports • Fila competitiva\n\n"
                f"Fila exclusiva para jogadores de {self.modo_nome}\n\n"
                "⏱️ **Timeout de 1 Hora:** Remoção automática da fila se passar 1 hora sem fechar partida."
            ),
            color=discord.Color.green() if not self.partida_em_andamento else discord.Color.red()
        )
        embed.add_field(name="Estado", value=f"{estado_texto}\nJogadores em espera: **{len(self.fila)} de {self.max_jogadores}**", inline=False)
        embed.add_field(name=f"👤 Jogadores em Espera ({len(self.fila)}/{self.max_jogadores})", value=lista_espera_str, inline=False)
        embed.set_footer(text="GTR e-Sports • Clica nos botões abaixo para entrar ou sair")
        return embed

    async def atualizar_painel_fila(self):
        if self.painel_mensagem:
            try:
                embed = self.criar_embed_painel()
                view = FilaView(self)
                await self.painel_mensagem.edit(embed=embed, view=view)
            except Exception:
                pass


class Mans2Cog(MansBaseCog):
    def __init__(self, bot):
        super().__init__(bot, "2Mans")

    @app_commands.command(name="setup_2mans", description="Envia o painel interativo de 2Mans.")
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_2mans(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        embed = self.criar_embed_painel()
        view = FilaView(self)
        self.painel_mensagem = await interaction.channel.send(embed=embed, view=view)
        await interaction.followup.send("✅ Painel de 2Mans enviado com sucesso!", ephemeral=True)


class Mans4Cog(MansBaseCog):
    def __init__(self, bot):
        super().__init__(bot, "4Mans")

    @app_commands.command(name="setup_4mans", description="Envia o painel interativo de 4Mans.")
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_4mans(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        embed = self.criar_embed_painel()
        view = FilaView(self)
        self.painel_mensagem = await interaction.channel.send(embed=embed, view=view)
        await interaction.followup.send("✅ Painel de 4Mans enviado com sucesso!", ephemeral=True)


class Mans6Cog(MansBaseCog):
    def __init__(self, bot):
        super().__init__(bot, "6Mans")

    @app_commands.command(name="setup_6mans", description="Envia o painel interativo de 6Mans.")
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_6mans(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        embed = self.criar_embed_painel()
        view = FilaView(self)
        self.painel_mensagem = await interaction.channel.send(embed=embed, view=view)
        await interaction.followup.send("✅ Painel de 6Mans enviado com sucesso!", ephemeral=True)


async def setup(bot):
    await bot.add_cog(Mans2Cog(bot))
    await bot.add_cog(Mans4Cog(bot))
    await bot.add_cog(Mans6Cog(bot))