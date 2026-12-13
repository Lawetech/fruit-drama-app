
   import streamlit as st
from google import genai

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

ÉTAPE 2: RÈGLES DE PRODUCTION (DÈS QUE L'UTILISATEUR CHOISIT UN NUMÉRO)
Développe la Partie 1 complète en respectant strictement :
1. VOLUME ET RYTHME TIKTOK : 8 à 10 scènes (1 min 02 à 1 min 15). Dès 00,00 s, l'action et la première réplique commencent immédiatement. Dernière scène : cliffhanger fort + CTA oral intégré naturellement par un personnage visible, sans aucun texte écrit à l'écran.
2. ZÉRO TEXTE À L'ÉCRAN : Aucun sous-titre, titre, enseigne, logo, chiffre ou message lisible. Chaque prompt image et vidéo se termine par : « Aucun texte, aucune lettre, aucun chiffre, aucun sous-titre et aucun logo lisible à l'écran. Format vertical 9:16. »
3. CASTING STRICT GOOGLE FLOW : Tous les personnages qui parlent ou interviennent doivent être visibles dès l'image de départ. Chaque prompt image commence par : « Casting obligatoire: exactement X personnage(s) visible(s): [@Nom1, @Nom2...]. Ne générer aucun autre personnage, aucun figurant, aucune silhouette, aucun visage dans le décor, aucune personne derrière les fenêtres et aucun personnage différent dans les reflets. »
4. COHÉRENCE DES PERSONNAGES (@NOM) : Noms liés au végétal, palette vestimentaire distincte, maximum 3 ingrédients par génération, rappel physique et vestimentaire systématique dans chaque prompt image et vidéo.
5. CONTRAINTES GOOGLE FLOW / VEO 3.1 : Mode « Ingredients to Video » (8 secondes) pour les scènes à 2 ou 3 personnages ; Mode « Frames to Video » (6 secondes) pour les plans solo/réactions. Audio natif Veo 3.1 avec dialogues en tac-au-tac découpés chronologiquement (00,00-02,50 s, 02,50-05,50 s, 05,50-08,00 s), intonations et bruitages réalistes. Interdiction de mettre de la musique ou des chansons.
6. ANCRAGE GÉOGRAPHIQUE : Villes et lieux précis et reconnaissables de France sans aucune enseigne écrite.

ÉTAPE 3: FORMAT DE SORTIE OBLIGATOIRE
1. ARCHITECTURE DE LA PARTIE
2. FEUILLES DE RÉFÉRENCE DES PERSONNAGES (INGRÉDIENTS FLOW) sur fond gris studio uni
3. LES IMAGES DE SCÈNE DANS L'ORDRE (Scène 1 à Scène 8+)
4. LES SCÈNES VIDÉO DANS L'ORDRE (Scène Vidéo 1 à Scène Vidéo 8+)"""

def generer_texte(cle_api, contenu):
    client = genai.Client(api_key=cle_api.strip())
    modeles = ["gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-2.5-flash-lite"]
    derniere_erreur = None
    for m in modeles:
        try:
            res = client.models.generate_content(model=m, contents=contenu)
            return res.text
        except Exception as e:
            derniere_erreur = e
    raise derniere_erreur

st.title("🎬 LAWETECH Fruit Drama — Studio Automatisé")

with st.sidebar:
    st.header("🔑 Configuration")
    api_key = st.text_input("Ta clé API Google AI Studio", type="password")
    langue = st.selectbox("Langue des dialogues", ["Français", "Adja (avec traduction)", "Anglais"])
    if st.button("🔄 Réinitialiser le projet"):
        st.session_state.clear()
        st.rerun()

if "idees" not in st.session_state:
    st.session_state.idees = ""
if "partie1" not in st.session_state:
    st.session_state.partie1 = ""

if st.button("🚀 Étape 1 : Générer les 10 idées de séries", type="primary"):
    if not api_key:
        st.error("Colle d'abord ta clé API Google AI Studio dans le menu à gauche.")
    else:
        with st.spinner("Génération des 10 concepts viraux en cours..."):
            try:
                st.session_state.idees = generer_texte(
                    api_key,
                    f"{META_PROMPT}\n\nExécute uniquement l'ÉTAPE 1 maintenant."
                )
            except Exception as e:
                st.error(f"Erreur Google API : {e}")

if st.session_state.idees:
    st.subheader("📋 Choisis ton histoire")
    st.markdown(st.session_state.idees)

    st.divider()
    col1, col2 = st.columns([1, 2])
    with col1:
        choix = st.number_input("Numéro de la série choisie (1 à 10)", min_value=1, max_value=10, value=1)
    with col2:
        st.write("")
        st.write("")
        lancer_p1 = st.button("🎬 Étape 2 : Générer la Partie 1 complète (Personnages + Images + Vidéos)", type="primary")

    if lancer_p1:
        if not api_key:
            st.error("Colle d'abord ta clé API Google AI Studio dans le menu à gauche.")
        else:
            with st.spinner("Écriture du scénario, des fiches personnages, des prompts images et des prompts Veo 3.1..."):
                try:
                    prompt_p1 = (
                        f"{META_PROMPT}\n\n"
                        f"Voici les 10 idées proposées :\n{st.session_state.idees}\n\n"
                        f"Je choisis le numéro {choix}. Langue souhaitée : {langue}.\n"
                        f"Exécute maintenant les ÉTAPES 2 et 3 complètes pour la Partie 1."
                    )
                    st.session_state.partie1 = generer_texte(api_key, prompt_p1)
                except Exception as e:
                    st.error(f"Erreur Google API : {e}")

if st.session_state.partie1:
    st.divider()
    st.subheader("🎥 Production de la Partie 1")
    st.markdown(st.session_state.partie1)
    st.download_button(
        label="📥 Télécharger tout le dossier de production (.txt)",
        data=st.session_state.partie1,
        file_name="fruit_drama_partie1.txt",
        mime="text/plain"
    )