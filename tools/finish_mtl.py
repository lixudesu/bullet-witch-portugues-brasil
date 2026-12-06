"""Traduções diretas de contadores e mensagens repetidas; sem serviço externo."""
import re


def finish(s):
    if s.startswith("<col yellow>[Move]<col end>") and "View Controls" in s:
        return "<col yellow>[Mover]<col end>\nMova <kico mcha> na direção desejada. Incline pouco para andar e mais para correr.\n\n<col yellow>[Controlar a câmera]<col end>\nUse <kico mcam> para mover a câmera ao redor de Alicia, observar os arredores e alinhar os tiros."
    if s.startswith("Ancient Wall\n") and "<kico mgc>" in s:
        return "Muralha Ancestral\nCria uma parede mágica à sua frente.\n\n<col yellow>[Como conjurar]<col end>\nPressione <kico mgc> para abrir o anel mágico e <ico key_b> para conjurar.\n<col yellow>[Efeito da magia]<col end>\nA parede desaparece após algum tempo ou ao receber muito dano. Use-a para se proteger dos tiros ou bloquear passagens por um breve período."
    if s.startswith("Sacrifice\n") and "<kico mgc>" in s:
        return "Sacrifício\nCura pessoas gravemente feridas usando seu sangue.\n\n<col yellow>[Como conjurar]<col end>\nPressione <kico mgc> para abrir o anel mágico e <ico key_lrm> para ir ao segundo anel. Conjure com <ico key_b>.\n<col yellow>[Efeito da magia]<col end>\nDoe parte do seu sangue (HP) para curar os feridos. Só funciona se houver pessoas feridas por perto. É mais eficaz junto de quem está encolhido de dor."
    if s.startswith("Tornado\n") and "<kico mgc>" in s:
        return "Tornado\nMagia poderosa que invoca um tornado gigante e lança tudo pelos ares.\n\n<col yellow>[Como conjurar]<col end>\nPressione <kico mgc> para abrir o anel mágico e <ico key_lrm> para ir ao terceiro anel. Conjure com <ico key_b>.\n<col yellow>[Efeito da magia]<col end>\nO tornado arremessa tudo em seu caminho. Consome muito MP, mas é excelente contra helicópteros e grandes grupos de inimigos."
    if s.startswith("<col yellow>Basic Controls<col end>"):
        if "<ico key_lb>" in s:
            return "<col yellow>Controles Básicos<col end>\n\n<col yellow>[Mover]<col end>\nMova-se com <kico mcha>. Use <kico mcam> para ajustar a câmera.\n<col yellow>[Atirar]<col end>\nAtire com <kico sht>. Clique em <kico mcam> para trocar a visão.\n<col yellow>[Magia]<col end>\nPressione <ico key_lb> (ou <ico key_rb>) para mostrar o anel mágico. Pressione novamente para mudar de nível. Use <ico key_a>, <ico key_b> ou <ico key_x> para conjurar."
        if "<kico sqt>" not in s:
            return "<col yellow>Controles Básicos<col end>\n\n<col yellow>[Mover]<col end>\nMova-se com <kico mcha>. Use <kico mcam> para ajustar a câmera.\n<col yellow>[Atirar]<col end>\nAtire com <kico sht>. Clique em <kico zom> para trocar a visão.\n<col yellow>[Magia]<col end>\nPressione <kico mgc> para mostrar o anel mágico. Pressione novamente para mais magias. Use <ico key_a>, <ico key_b> ou <ico key_x> para conjurar."
        return "<col yellow>Controles Básicos<col end>\n\n<col yellow>[Mover]<col end>\nMova-se com <kico mcha> e ajuste a câmera com <kico mcam>.\n<col yellow>[Atirar]<col end>\nPressione <kico sht> para atirar. Clique em <kico zom> para trocar a visão.\n<col yellow>[Magia]<col end>\nPressione <kico mgc> para abrir o anel mágico. Pressione de novo para mais magias. Use <ico key_a>, <ico key_b> ou <ico key_x> para conjurar. Clique em <kico sqt> para correr."
    if not re.search(r"[A-Za-z]", re.sub(r"<[^>]+>", "", s)) or re.fullmatch(r"mem\d+", s):
        return s
    m = re.fullmatch(r"Stage (\d+)(?: ([A-Z]{3}))?", s)
    if m:
        months = dict(JAN="JAN", FEB="FEV", MAR="MAR", APR="ABR", MAY="MAI", JUN="JUN", JUL="JUL", AUG="AGO", SEP="SET", OCT="OUT", NOV="NOV", DEC="DEZ")
        return "Fase "+m[1]+(" "+months[m[2]] if m[2] else "")
    replacements = {
        "The following spells cannot be used:": "As seguintes magias não podem ser usadas:",
        "The following spell cannot be used:": "A seguinte magia não pode ser usada:",
        "Element Shot": "Disparo Elemental", "Rose Spear": "Lança de Rosas", "Ravens Panic": "Pânico dos Corvos",
        "Will Power": "Força de Vontade", "Sacrifice": "Sacrifício", "Tornado": "Tornado", "Lightining": "Relâmpago", "Lightning": "Relâmpago", "Meteor": "Meteoro", "Meteo": "Meteoro", "Time OVER": "TEMPO!",
        "Clad in Streaming Black": "Vestida de Negro", "City of Screams": "Cidade dos Gritos", "10,000ft of Flames": "3.000 metros em Chamas", "Dawn in the Valley": "Amanhecer no Vale", "The Bound Soul": "A Alma Acorrentada", "The End of Chaos": "O Fim do Caos", "Extra Edition": "Edição Extra", "Great spells unlocked": "Grandes magias liberadas", "A new version of the stage": "Uma nova versão da fase", "The restrictions on all great magic spells have been unlocked": "Todas as restrições das grandes magias foram removidas",
        "Mission Objective": "Objetivo da Missão", "Eliminate Tri-Serpent": "Elimine Tri-Serpent", "Eliminate all": "Elimine todos os", "Geists and survive until the": "geists e sobreviva até o limite de", "30 minutes": "30 minutos", "time limit expires": "", "Escape from the airport": "Fuja do aeroporto", "Reach the Resistance base": "Chegue à base da Resistência", "Defeat the target": "Derrote o alvo", "Open the barrier on the bridge to the city": "Remova a barreira na ponte para a cidade", "Reach the deepest part of the forest where the ritual took place": "Chegue ao fundo da floresta onde ocorreu o ritual", "Reach the manhole deep inside the city": "Chegue ao bueiro no interior da cidade", "Defeat all of the": "Derrote todos os", "Reach the goal area": "Chegue à área de destino", "within the 7 minute": "dentro de 7 minutos", "time limit": "", "Walnut Heads": "Cabeças de Noz", "Walnut Head": "Cabeça de Noz",
    }
    if s.startswith("<col") and any(x in s for x in ("following spell", "Extra Edition", "Great spells unlocked", "Mission Objective", "Time OVER")):
        for source, target in replacements.items():
            s = s.replace(source, target)
        return s
    return None
