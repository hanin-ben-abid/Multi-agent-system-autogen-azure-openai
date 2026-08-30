import streamlit as st
import queue
import time
from datetime import datetime
from orchestrator import lancer_workflow_streaming

st.set_page_config(
    page_title="OrchestrAI",
    page_icon="🧭",
    layout="wide",
)

AVATARS = {
    "user_proxy": "🧑",
    "planificateur": "🗂️",
    "codeur": "💻",
    "reviseur": "🔍",
}

AGENTS_INFO = {
    "planificateur": {"label": "Planificateur", "icone": "🗂️"},
    "codeur": {"label": "Codeur", "icone": "💻"},
    "reviseur": {"label": "Réviseur", "icone": "🔍"},
}

if "historique_sessions" not in st.session_state:
    st.session_state.historique_sessions = []

# =====================================================
# STYLE
# =====================================================
st.markdown("""
<style>
.header-banner {
    background: linear-gradient(135deg, #0F1B3D 0%, #143C5C 100%);
    padding: 28px 32px; border-radius: 14px; margin-bottom: 24px;
}
.header-banner h1 { color: white; margin: 0; font-size: 30px; }
.header-banner p { color: #7FDBDA; margin: 6px 0 0 0; font-size: 15px; }

.agent-card {
    border-radius: 12px; padding: 18px; text-align: center;
    border: 2px solid #E5E9F0; background: #F7F9FC; transition: all 0.3s ease;
}
.agent-card.actif { border-color: #00B8A9; background: #E8FBF9; box-shadow: 0 0 0 3px rgba(0,184,169,0.15); }
.agent-card.termine { border-color: #8FBF9F; background: #F0F9F2; }
.agent-icone { font-size: 34px; }
.agent-label { font-weight: 600; color: #0F1B3D; margin-top: 6px; font-size: 15px; }
.agent-statut { font-size: 12px; color: #6B7280; margin-top: 3px; }

.result-banner {
    background: linear-gradient(135deg, #E8FBF9 0%, #F0F9F2 100%);
    border: 1px solid #00B8A9; border-radius: 12px; padding: 18px 22px; margin-bottom: 16px;
}
.result-banner h3 { color: #0F1B3D; margin: 0 0 4px 0; }
.result-banner p { color: #4B5563; margin: 0; font-size: 13px; }

div[data-testid="stMetric"] {
    background: #F7F9FC; border-radius: 10px; padding: 10px; border: 1px solid #E5E9F0;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="header-banner">
    <h1>🧭 OrchestrAI</h1>
    <p>Système multi-agents — Propulsé par AutoGen + Azure OpenAI (GPT-5)</p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# SIDEBAR
# =====================================================
with st.sidebar:
    st.subheader("🎯 Cas d'usage")
    cas_usage = st.selectbox(
        "Choisir le workflow",
        ["Génération de code (Planificateur → Codeur → Réviseur)",
         "Recherche + Rédaction (Research → Writer → Reviewer)",
         "Code + Tests + Revue (Planificateur → Codeur → Testeur → Réviseur)"],
    )

    st.divider()
    st.subheader("⚙️ Paramètres")
    use_docker = st.toggle("Exécuter le code dans Docker (sandbox)", value=True)
    max_round = st.slider("Nombre maximum de tours (anti-boucle)", min_value=4, max_value=30, value=15)

    st.divider()
    st.subheader("📊 Dernière exécution")
    stats_placeholder = st.empty()

    st.divider()
    st.subheader("🕘 Historique")
    if st.session_state.historique_sessions:
        for item in reversed(st.session_state.historique_sessions):
            if st.button(f"💬 {item['heure']} · {item['requete'][:28]}...", key=item["id"], use_container_width=True):
                st.session_state.session_selectionnee = item
    else:
        st.caption("Aucune session pour l'instant.")

# =====================================================
# ZONE PRINCIPALE
# =====================================================
requete = st.text_area(
    "Votre requête",
    placeholder="Ex : Écris une fonction Python qui vérifie si un nombre est premier, avec des tests.",
    height=100,
)

lancer = st.button("🚀 Lancer les agents", type="primary", use_container_width=False)

if lancer:
    if not requete.strip():
        st.warning("Merci de saisir une requête avant de lancer.")
    else:
        from orchestrator import lancer_cas_usage_redaction_streaming, lancer_cas_usage_code_test_streaming

        message_queue = queue.Queue()
        if cas_usage.startswith("Recherche"):
            thread = lancer_cas_usage_redaction_streaming(requete, message_queue, max_iterations=3)
        elif cas_usage.startswith("Code + Tests"):
            thread = lancer_cas_usage_code_test_streaming(requete, message_queue, max_iterations=3)
        else:
            thread = lancer_workflow_streaming(requete, message_queue, max_round=max_round, use_docker=use_docker)
        st.subheader("🧩 Équipe d'agents")
        col1, col2, col3 = st.columns(3)
        cartes = {"planificateur": col1.empty(), "codeur": col2.empty(), "reviseur": col3.empty()}

        def rendre_carte(nom, etat):
            info = AGENTS_INFO[nom]
            classe = "actif" if etat == "en_cours" else ("termine" if etat == "termine" else "")
            statut_txt = {"attente": "En attente", "en_cours": "⚙️ En cours...", "termine": "✅ Terminé"}[etat]
            cartes[nom].markdown(f"""
            <div class="agent-card {classe}">
                <div class="agent-icone">{info['icone']}</div>
                <div class="agent-label">{info['label']}</div>
                <div class="agent-statut">{statut_txt}</div>
            </div>
            """, unsafe_allow_html=True)

        etats_agents = {"planificateur": "attente", "codeur": "attente", "reviseur": "attente"}
        for nom in etats_agents:
            rendre_carte(nom, "attente")

        with st.expander("💬 Voir les échanges détaillés entre agents", expanded=False):
            conteneur_chat = st.container()

        statut = st.empty()
        resultat_final = None
        erreur = None
        nb_messages = 0
        debut = time.time()
        tous_messages = []

        statut.info("⏳ Les agents travaillent... (0 échange, 0s)")

        while thread.is_alive() or not message_queue.empty():
            try:
                msg = message_queue.get(timeout=0.3)
            except queue.Empty:
                duree = int(time.time() - debut)
                statut.info(f"⏳ Les agents travaillent... ({nb_messages} échanges, {duree}s)")
                continue

            if msg["type"] == "done":
                resultat_final = msg["content"]
                for nom in etats_agents:
                    rendre_carte(nom, "termine")
                cout = msg["cout"]
                total_tokens = msg['prompt_tokens'] + msg['completion_tokens']
                with stats_placeholder.container():
                    c1, c2 = st.columns(2)
                    c1.metric("Tokens", total_tokens)
                    c2.metric("Tours", f"{msg['nb_tours']}/{msg['max_round']}")
                    st.metric("Coût estimé", f"${cout:.4f}")
                st.session_state.historique_sessions.append({
                    "id": f"session_{len(st.session_state.historique_sessions)}",
                    "heure": datetime.now().strftime("%H:%M"),
                    "requete": requete,
                })
                break
            elif msg["type"] == "error":
                erreur = msg["content"]
                break
            else:
                nb_messages += 1
                agent_nom = msg["agent"]
                tous_messages.append(msg)
                if agent_nom in etats_agents:
                    etats_agents = {k: ("termine" if k != agent_nom and etats_agents[k] == "en_cours" else v)
                                    for k, v in etats_agents.items()}
                    etats_agents[agent_nom] = "en_cours"
                    for nom in etats_agents:
                        rendre_carte(nom, etats_agents[nom])

                with conteneur_chat.chat_message(agent_nom, avatar=AVATARS.get(agent_nom, "🤖")):
                    st.markdown(f"**{agent_nom}**")
                    st.markdown(msg["content"] or "*(appel d'outil)*")

        duree_totale = int(time.time() - debut)

        if erreur:
            statut.error(f"❌ Une erreur est survenue : {erreur}")
        else:
            statut.empty()
            st.balloons()
            st.markdown(f"""
            <div class="result-banner">
                <h3>🎉 Code validé avec succès</h3>
                <p>{nb_messages} échanges · {duree_totale}s · Agents : Planificateur, Codeur, Réviseur</p>
            </div>
            """, unsafe_allow_html=True)

            if resultat_final:
                tab1, tab2 = st.tabs(["📄 Résultat final", "🔍 Détail de la conversation"])
                with tab1:
                    st.markdown(resultat_final)
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    st.download_button(
                        label="⬇️ Télécharger le résultat",
                        data=resultat_final,
                        file_name=f"resultat_agents_{timestamp}.py",
                        mime="text/plain",
                    )
                with tab2:
                    for m in tous_messages:
                        st.markdown(f"**{m['agent']}** : {m['content'] or '*(appel d’outil)*'}")
                        st.divider()
