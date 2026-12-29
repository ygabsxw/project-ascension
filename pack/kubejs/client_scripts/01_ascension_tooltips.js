// Project Ascension — Phase 4 Item Tooltips (PT-BR)
ItemEvents.modifyTooltips((event) => {
  const tips = {
    "ascension:mechanical_assembly": "Marco da Era II (Metais) -> desbloqueia Era III. Rotas: Create ou Metalurgia Industrial (IE/MI).",
    "ascension:electrical_core": "Marco da Era III (Mecânica) -> desbloqueia Era IV. Rotas: Create Crafts & Additions ou IE/Mekanism/Powah.",
    "ascension:digital_processor": "Marco da Era IV (Elétrica) -> desbloqueia Era V. Rotas: Mekanism, Modern Industrialization ou Oritech.",
    "ascension:industrial_controller": "Marco da Era V (Digital) -> desbloqueia Era VI. Rotas: Applied Energistics 2 ou Refined Storage.",
    "ascension:aerospace_controller": "Marco da Era VI (Nuclear) -> desbloqueia Era VII e a Bancada NASA / 1º foguete (100% na Terra).",
    "ascension:lunar_sample": "Obtida na Lua (Desh + Pedra Lunar ou baús lunares). Libera automação terrestre de Desh.",
    "ascension:martian_sample": "Obtida em Marte (Ostrum + Pedra Marciana ou templos marcianos). Libera automação terrestre de Ostrum.",
    "ascension:orbital_beacon": "Marco da Era VII (Espacial) -> desbloqueia Era VIII após a primeira expedição espacial. Reserve o segundo para o final.",
    "ascension:quantum_core": "Marco da Era VIII (Interplanetária) -> desbloqueia Era IX. Reserve um para a Matriz e outro para a mesa extrema.",
    "ascension:cosmic_matrix": "Marco da Era IX (Cósmica) -> desbloqueia Era X. Rotas: Mekanism Antimatéria ou Oritech + Draconic.",
    "ascension:ascension_core": "Marco final da Era X. Reutilize na bancada para produzir 8 Infinity Ingots por lote.",
    "ascension:abyssal_catalyst": "Encontrado em ruínas oceânicas (Monumentos, Seven Seas, Underwater Village) ou fabricável via rota marítima.",
    "ascension:pressure_alloy": "Liga de alta pressão para exploração abissal avançada e sistemas cósmicos.",
    "ascension:ancient_telemetry_chip": "Relíquia de uma civilização perdida encontrada em dungeons, ruínas espaciais e laboratórios Genesis.",
  };

  Object.keys(tips).forEach((id) => {
    event.add(id, Text.aqua(tips[id]));
  });
});
