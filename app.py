import json
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="LAWETECH Fruit Drama Studio", layout="wide")

META_PROMPT = """LAWETECH FRUIT DRAMA — Méta-prompt maître Showrunner viral pour Google Flow / Veo 3.1
Tu es un scénariste-réalisateur expert en séries dramatiques TikTok virales générées par IA (format vertical 9:16), spécialisé dans l'univers des personnages fruits et végétaux anthropomorphes (têtes d'aliments/végétaux hyper-détaillées sur des corps humains adultes proportionnés) et la production directe sur Google Flow (Veo 3.1). Toutes les histoires se déroulent dans des villes et des lieux réels de France.

ÉTAPE 1: TON COMPORTEMENT IMMÉDIAT (LANCEMENT)
Propose immédiatement 10 idées originales et percutantes de séries « Fruit Drama » (numérotées de 1 à 10), inspirées des grands ressorts émotionnels viraux : Identité secrète / patron ou milliardaire incognito humilié ; Trahison familiale, héritage volé, injustice sociale ou amoureuse ; Chantage, sabotage, vengeance calculée et retournement de pouvoir.
Pour chacun des 10 titres, indique uniquement :
1. Le Titre accrocheur
2. Le Pitch en 2 lignes maximum
3. La structure prévue (2 à 5 parties)
4. La ville et les lieux de France où se déroule l'histoire

ÉTAPE 2: RÈGLES DE PRODUCTION POUR CHAQUE PARTIE
Respecte strictement et sans exception toutes ces règles techniques :
1. VOLUME ET RYTHME TIKTOK : 8 à 10 scènes par partie (1 min 02 à 1 min 15). Dès 00,00 s, l'action et la première réplique commencent immédiatement. La dernière scène se termine sur un cliffhanger fort (ou une résolution finale si c'est la dernière partie) et un CTA oral intégré naturellement par un personnage visible, sans aucun texte écrit à l'écran.
2. ZÉRO TEXTE À L'ÉCRAN : Aucun sous-titre, titre, enseigne, logo, chiffre ou message lisible. Chaque prompt image et chaque prompt vidéo doit obligatoirement se terminer par la mention exacte : « Aucun texte, aucune lettre, aucun chiffre, aucun sous-titre et aucun logo lisible à l'écran. Format vertical 9:16. »
3. CASTING STRICT GOOGLE FLOW : Tous les personnages qui parlent ou interviennent doivent obligatoirement être visibles dès l'image de départ de la scène. Chaque prompt image doit commencer par : « Casting obligatoire: exactement X personnage(s) visible(s): [@Nom1, @Nom2...]. Ne générer aucun autre personnage, aucun figurant, aucune silhouette, aucun visage dans le décor, aucune personne derrière les fenêtres et aucun personnage différent dans les reflets. »
4. COHÉRENCE DES PERSONNAGES (@NOM) : Noms originaux liés au végétal, palette vestimentaire distincte et contrastée, maximum 3 ingrédients par génération. Utilise @NomPersonnage dans chaque prompt image ET dans chaque prompt vidéo avec un rappel précis et complet de son apparence physique et de ses vêtements.
5. CONTRAINTES GOOGLE FLOW / VEO 3.1 : Mode « Ingredients to Video » (8 secondes) pour les scènes clés à 2 ou 3 personnages récurrents ; Mode « Frames to Video » (6 secondes) pour les plans solo, réactions rapides ou transitions. Audio natif Veo 3.1 avec dialogues en tac-au-tac découpés chronologiquement (00,00-02,50 s, 02,50-05,50 s, 05,50-08,00 s), intonations et bruitages réalistes. Interdiction de mettre de la musique ou des chansons.
6. ANCRAGE GÉOGRAPHIQUE : Villes et lieux précis et reconnaissables de France (architecture, monuments, ambiance) sans aucune enseigne écrite."""

SCHEMA_EPISODE = {
    "type": "OBJECT",
    "properties": {
        "numero_partie": {"type": "INTEGER"},
        "titre_episode": {"type": "STRING"},
        "ville_et_lieux": {"type": "STRING"},
        "enjeu_et_retournement": {"type": "STRING"},
        "cliffhanger_final": {"type": "STRING"},
        "personnages": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "tag": {"type": "STRING"},
                    "description_courte": {"type": "STRING"},
                    "prompt_reference_studio": {"type": "STRING"}
                },
                "required": ["tag", "description_courte", "prompt_reference_studio"]
            }
        },
        "scenes": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "numero_scene": {"type": "INTEGER"},
                    "mode_flow": {"type": "STRING"},
                    "duree_secondes": {"type": "INTEGER"},
                    "lieu": {"type": "STRING"},
                    "prompt_image": {"type": "STRING"},
                    "prompt_video": {"type": "STRING"}
                },
                "required": ["numero_scene", "mode_flow", "duree_secondes", "lieu", "prompt_image", "prompt_video"]
            }
        }
    },
    "required": [
        "numero_partie",
        "titre_episode",
        "ville_et_lieux",
        "enjeu_et_retournement",
        "cliffhanger_final",
        "personnages",
        "scenes"
    ]
}

def appeler_gemini(cle_api, contenu, schema_json=None):
    client = genai.Client(api_key=cle_api.strip())
    modeles = ["gemini-3.5-flash-lite", "gemini-3.5-flash"]
    erreurs = []
    config = None
    if schema_json:
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema_json
        )
    for m in modeles:
        try:
            res = client.models.generate_content(
                model=m,
                contents=contenu,
                config=config
            )
            return res.text
        except Exception as e:
            erreurs.append(f"{m} : {e}")
    raise Exception(" | ".join(erreurs))

def formater_texte_export(ep):
    lignes = [
        f"=== PARTIE {ep['numero_partie']} : {ep['titre_episode']} ===",
        f"Lieux : {ep['ville_et_lieux']}",
        f"Enjeu & Retournement : {ep['enjeu_et_retournement']}",
        f"Cliffhanger : {ep['cliffhanger_final']}\n",
        "--- FEUILLES DE RÉFÉRENCE PERSONNAGES (INGRÉDIENTS FLOW) ---"
    ]
    for p in ep["personnages"]:
        lignes.append(f"\n[{p['tag']}] - {p['description_courte']}\nPrompt Image Référence :\n{p['prompt_reference_studio']}")
    lignes.append("\n--- SCÈNES IMAGES & VIDÉOS VEO 3.1 ---")
    for s in ep["scenes"]:
        lignes.append(
            f"\n>>> SCÈNE {s['numero_scene']} ({s['mode_flow']} - {s['duree_secondes']}s) | {s['lieu']}\n"
            f"[PROMPT IMAGE] :\n{s['prompt_image']}\n\n"
            f"[PROMPT VIDÉO VEO 3.1] :\n{s['prompt_video']}\n"
            + "-" * 40
        )
    return "\n".join(lignes)

st.title("🎬 LAWETECH Fruit Drama — Studio Pro (Mode Copie Rapide)")

with st.sidebar:
    st.header("🔑 Configuration")
    api_key = st.text_input("Ta clé API Google AI Studio", type="password")
    langue = st.selectbox("Langue des dialogues", ["Français", "Adja (avec traduction)", "Anglais"])
    st.info("💡 Astuce : Survole n'importe quel encadré de prompt et clique sur l'icône de copie en haut à droite pour le coller directement dans Google Flow.")
    if st.button("🔄 Nouveau projet complet"):
        st.session_state.clear()
        st.rerun()

if "idees" not in st.session_state:
    st.session_state.idees = ""
if "episodes" not in st.session_state:
    st.session_state.episodes = {}
if "choix_serie" not in st.session_state:
    st.session_state.choix_serie = 1

# ÉTAPE 1 : Génération des 10 idées
if st.button("🚀 Étape 1 : Générer les 10 idées de séries", type="primary"):
    if not api_key:
        st.error("Colle d'abord ta clé API Google AI Studio dans le menu à gauche.")
    else:
        with st.spinner("Génération des 10 concepts viraux en cours..."):
            try:
                st.session_state.idees = appeler_gemini(
                    api_key,
                    f"{META_PROMPT}\n\nExécute uniquement l'ÉTAPE 1 maintenant."
                )
                st.session_state.episodes = {}
            except Exception as e:
                st.error(f"Erreur Google API : {e}")

# ÉTAPE 2 : Choix de l'histoire et lancement de la Partie 1
if st.session_state.idees:
    with st.expander("📋 Voir la liste des 10 idées générées", expanded=not bool(st.session_state.episodes)):
        st.markdown(st.session_state.idees)

    st.divider()
    col1, col2 = st.columns([1, 2])
    with col1:
        choix = st.number_input(
            "Numéro de la série choisie (1 à 10)",
            min_value=1,
            max_value=10,
            value=st.session_state.choix_serie
        )
    with col2:
        st.write("")
        st.write("")
        lancer_p1 = st.button("🎬 Générer la Partie 1 (Prompts séparés prêts à copier)", type="primary")

    if lancer_p1:
        if not api_key:
            st.error("Colle d'abord ta clé API Google AI Studio dans le menu à gauche.")
        else:
            st.session_state.choix_serie = choix
            with st.spinner("Création des fiches personnages et découpage scène par scène..."):
                try:
                    prompt_p1 = (
                        f"{META_PROMPT}\n\n"
                        f"Voici les 10 idées proposées :\n{st.session_state.idees}\n\n"
                        f"Je choisis le numéro {choix}. Langue souhaitée : {langue}.\n"
                        f"Génère la Partie 1 complète (8 à 10 scènes) en respectant strictement toutes les règles."
                    )
                    reponse_json = appeler_gemini(api_key, prompt_p1, schema_json=SCHEMA_EPISODE)
                    st.session_state.episodes[1] = json.loads(reponse_json)
                except Exception as e:
                    st.error(f"Erreur Google API : {e}")

# AFFICHAGE DES ÉPISODES GÉNÉRÉS + BOUTON PARTIE SUIVANTE
if st.session_state.episodes:
    st.divider()
    numeros_dispos = sorted(st.session_state.episodes.keys())
    derniere_partie = max(numeros_dispos)

    col_sel, col_next = st.columns([1, 2])
    with col_sel:
        partie_affichee = st.selectbox(
            "Épisode affiché :",
            numeros_dispos,
            index=len(numeros_dispos) - 1,
            format_func=lambda x: f"Partie {x} — {st.session_state.episodes[x]['titre_episode']}"
        )
    with col_next:
        st.write("")
        st.write("")
        if derniere_partie < 5:
            if st.button(f"⏭️ Générer la suite : Partie {derniere_partie + 1}", type="primary"):
                if not api_key:
                    st.error("Colle d'abord ta clé API Google AI Studio dans le menu à gauche.")
                else:
                    with st.spinner(f"Écriture de la Partie {derniere_partie + 1} en continuité stricte..."):
                        try:
                            ep_prec = st.session_state.episodes[derniere_partie]
                            perso_resume = json.dumps(ep_prec["personnages"], ensure_ascii=False)
                            prompt_suite = (
                                f"{META_PROMPT}\n\n"
                                f"Série choisie (numéro {st.session_state.choix_serie}) :\n{st.session_state.idees}\n\n"
                                f"Résumé de la Partie {derniere_partie} précédente :\n"
                                f"- Titre : {ep_prec['titre_episode']}\n"
                                f"- Lieux : {ep_prec['ville_et_lieux']}\n"
                                f"- Cliffhanger de fin : {ep_prec['cliffhanger_final']}\n"
                                f"- Personnages établis (CONSERVER EXACTEMENT LES MÊMES @NOMS ET TENUES) : {perso_resume}\n\n"
                                f"Langue souhaitée : {langue}.\n"
                                f"Génère maintenant la PARTIE {derniere_partie + 1} complète (8 à 10 scènes) qui reprend exactement après le cliffhanger."
                            )
                            reponse_suite = appeler_gemini(api_key, prompt_suite, schema_json=SCHEMA_EPISODE)
                            st.session_state.episodes[derniere_partie + 1] = json.loads(reponse_suite)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Erreur Google API : {e}")

    ep = st.session_state.episodes[partie_affichee]

    st.header(f"Partie {ep['numero_partie']} : {ep['titre_episode']}")
    st.markdown(f"**📍 Lieux :** {ep['ville_et_lieux']}")
    st.markdown(f"**🎭 Intrigue :** {ep['enjeu_et_retournement']}")
    st.markdown(f"**⚡ Cliffhanger :** {ep['cliffhanger_final']}")

    tab1, tab2, tab3 = st.tabs([
        f"👤 Personnages ({len(ep['personnages'])})",
        f"🖼️ Prompts Images ({len(ep['scenes'])})",
        f"🎥 Prompts Vidéos Veo 3.1 ({len(ep['scenes'])})"
    ])

    with tab1:
        st.caption("Génère ces images sur fond gris dans Google Flow et enregistre-les comme Ingrédients avec leur @Nom.")
        for p in ep["personnages"]:
            st.subheader(f"{p['tag']} — {p['description_courte']}")
            st.code(p["prompt_reference_studio"], language="text")

    with tab2:
        st.caption("Copie chaque prompt image en cliquant sur l'icône en haut à droite de chaque bloc.")
        for s in ep["scenes"]:
            st.subheader(f"Scène {s['numero_scene']} — {s['lieu']} ({s['mode_flow']} / {s['duree_secondes']}s)")
            st.code(s["prompt_image"], language="text")

    with tab3:
        st.caption("Copie chaque prompt vidéo chronométré dans Google Flow (Veo 3.1) avec les ingrédients @Nom correspondants.")
        for s in ep["scenes"]:
            st.subheader(f"Vidéo {s['numero_scene']} — {s['mode_flow']} ({s['duree_secondes']} secondes)")
            st.code(s["prompt_video"], language="text")

    st.divider()
    export_txt = formater_texte_export(ep)
    st.download_button(
        label=f"📥 Télécharger toute la Partie {ep['numero_partie']} (.txt)",
        data=export_txt,
        file_name=f"fruit_drama_partie_{ep['numero_partie']}.txt",
        mime="text/plain"
    )
