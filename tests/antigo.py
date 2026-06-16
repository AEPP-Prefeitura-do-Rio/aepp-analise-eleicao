
if st.session_state.id_municipio != "Clique em um município":
    # Corta o df_total só para o município clicado
    df_total = df_total[df_total["id_municipio"] == st.session_state.id_municipio]
    
    # Pega as zonas únicas
    zonas = df_total["zona_eleitoral"].unique()

    # Ordena as zonas e transforma em string
    lista_zonas = sorted(list(zonas))
    lista_zonas_com_bairro = pega_bairro_zona(df_total, lista_zonas)

    # Dropdown com as zonas eleitorais
    zona_com_bairro = st.selectbox("Escolha a zona eleitoral:", ["Escolha uma zona"] + lista_zonas_com_bairro)

    if zona_com_bairro != "Escolha uma zona":
        zona_eleitoral = np.int64(zona_com_bairro.split(" (")[0])

        # Corta o df_total só para a zona escolhida
        df_total = df_total[df_total["zona_eleitoral"] == zona_eleitoral].reset_index(drop=True)

        turno = df_total.loc[0, "turno"]
        ano = df_total.loc[0, "ano"]
        nome_municipio = df_total.loc[0, "nome_municipio"]
        st.markdown(f"### **Candidatos mais votados no {turno}º turno da eleição de {ano} na zona {zona_eleitoral}<br>(município {nome_municipio})**",
                    unsafe_allow_html=True)
        
        # Ordena os candidatos por votos
        df_total = df_total.sort_values(by="votos", ascending=False)
        
        for i in range(len(df_total)):
            st.markdown(f"""
            ### **{df_total.loc[i, "nome_candidato"]}**

            - **Cargo:** {df_total.loc[i, "cargo"]}
            - **Nome na Urna:** {df_total.loc[i, "nome_urna"]}
            - **Partido:** {df_total.loc[i, "sigla_partido"]}
            - **Votos:** {df_total.loc[i, "votos"]}
            - **Resultado:** {df_total.loc[i, "resultado"]}
            """, unsafe_allow_html=True)

        # "nome_municipio", "zona_eleitoral", "cargo", "sigla_partido", "nome_candidato", "nome_urna", "votos", "resultado"]
