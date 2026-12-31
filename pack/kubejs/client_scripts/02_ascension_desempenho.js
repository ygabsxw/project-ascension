// Project Ascension: atalhos de desempenho, só no cliente.
// Não mudam item, receita, tag nem rede: guardam respostas que três mods recalculavam do zero.
// Se algo falhar, o mod segue pelo caminho lento original. Para desligar, apague este arquivo.
// Medições em docs/otimizacao-diagnostico.md e docs/otimizacao-resultado.md.

// O Rhino não aceita const dentro de try, então cada atalho é uma função e o try fica aqui.
const comReserva = (nome, atalho) => (evento) => {
  try {
    atalho(evento);
  } catch (erro) {
    console.warn(`[Project Ascension] Atalho ignorado (${nome}): ${erro}`);
  }
};

// Farmer's Delight 1.3.4: cada receita de tábua com ferramenta por habilidade ("machado", "pá")
// percorria o registro inteiro de itens, mesmo quando a habilidade era uma entre várias opções.
// A lista só depende da habilidade, então é feita uma vez.
// Roda antes do JEI, que começa neste mesmo evento.
const tabuaDeCorte = (event) => {
  const Habilidade = Java.loadClass("vectorwing.farmersdelight.common.crafting.ingredient.ItemAbilityIngredient");
  const Tipos = Java.loadClass("vectorwing.farmersdelight.common.registry.ModRecipeTypes");
  const Alternativas = Java.loadClass("net.neoforged.neoforge.common.crafting.CompoundIngredient");
  const listas = {};
  const contagem = { regras: 0 };
  const reaproveita = (ferramenta) => {
    const regra = ferramenta.getCustomIngredient();
    if (regra instanceof Alternativas) {
      regra.children().forEach(reaproveita);
    } else if (regra instanceof Habilidade) {
      const nome = regra.getItemAbility().name();
      if (listas[nome] === undefined) listas[nome] = ferramenta.getStackArray();
      else ferramenta.itemStacks = listas[nome];
      contagem.regras++;
    }
  };
  event.getRecipeManager().getAllRecipesFor(Tipos.CUTTING.get()).forEach((receita) => reaproveita(receita.value().getTool()));
  console.info(`[Project Ascension] Tábua de corte: ${contagem.regras} ferramentas por habilidade usam ${Object.keys(listas).length} listas.`);
};
NativeEvents.onEvent("highest", "net.neoforged.neoforge.client.event.RecipesUpdatedEvent", comReserva("tábua de corte", tabuaDeCorte));

// Lightman's Currency 2.3.0.6: itens e blocos sem variante ficam em um ArrayList, percorrido a cada
// consulta. Com mais de cem mil entradas, montar os modelos levava dezenas de segundos.
// Entregamos a lista já completa e com busca por hash.
// Blocos e itens não passam pelo JavaScript: o Rhino guardaria a ficha de cada classe deles para sempre,
// centenas de MB. O Java percorre os registros, e o script só vê as listas e as peças com variante.
const variantes = { prontas: false };
const indexaVariantes = () => {
  if (variantes.prontas) return;
  variantes.prontas = true;
  const Campos = Java.loadClass("org.apache.commons.lang3.reflect.FieldUtils");
  const Variantes = Java.loadClass("io.github.lightman314.lightmanscurrency.api.variants.VariantProvider");
  const Registros = Java.loadClass("net.minecraft.core.registries.BuiltInRegistries");
  const Lista = Java.loadClass("java.util.ArrayList");
  const Conjunto = Java.loadClass("com.google.common.collect.ImmutableSet");
  const Predicados = Java.loadClass("com.google.common.base.Predicates");

  const indexa = (campo, registro) => {
    const provedor = Campos.readStaticField(Variantes, campo, true);
    const pecas = registro.stream().toList();
    const nomes = pecas.stream().map(Campos.readField(provedor, "keyGetter", true)).toList();
    const comVariante = new Lista();
    Campos.readField(provedor, "providers", true).forEach((regra) => {
      const respostas = pecas.stream().map(regra).toList();
      const inicio = { em: 0 };
      respostas.stream().filter(Predicados.notNull()).toList().forEach((variante) => {
        const salto = respostas.subList(inicio.em, respostas.size()).indexOf(variante);
        comVariante.add(nomes.get(inicio.em + salto));
        inicio.em += salto + 1;
      });
    });
    const semVariante = new Lista(nomes);
    semVariante.removeIf(Predicados["in"](comVariante));
    Campos.writeField(provedor, "nullValues", Conjunto["copyOf(java.util.Collection)"](semVariante).asList(), true);
    return semVariante.size();
  };
  // Blocos primeiro: a regra de um item também consulta o bloco dele.
  const blocos = indexa("BLOCK_PROVIDER", Registros.BLOCK);
  const itens = indexa("ITEM_PROVIDER", Registros.ITEM);
  console.info(`[Project Ascension] Lightman's Currency: ${blocos} blocos e ${itens} itens sem variante indexados.`);
};
NativeEvents.onEvent("highest", "net.neoforged.neoforge.client.event.ModelEvent$ModifyBakingResult", comReserva("Lightman's Currency", indexaVariantes));

// Every Compat: para cada aba do criativo, o mod montava a lista inteira dele e descartava se a aba
// não fosse a sua. Aqui ele só trabalha na própria aba. As peças continuam na aba do Every Compat e no JEI.
// A opção muda só na memória e volta ao valor do jogador antes de qualquer tela abrir.
// Em mundo local o servidor interno também monta abas, em outra thread: nesse caso não mexemos.
const aba = { original: null };
const opcaoDaAba = () => Java.loadClass("net.mehvahdjukaar.every_compat.configs.ECConfigs").TAB_ENABLED;
const devolveAba = () => {
  if (aba.original === null) return;
  opcaoDaAba().setValue(aba.original);
  aba.original = null;
};
const abaDoEveryCompat = (event) => {
  if (Client.getSingleplayerServer() != null) {
    devolveAba();
    return;
  }
  const opcao = opcaoDaAba();
  if (aba.original === null) aba.original = opcao.get();
  const Registro = Java.loadClass("net.mehvahdjukaar.every_compat.ECRegistry");
  const daVez = event.getTabKey().location().toString();
  const propria = Registro.MOD_TAB.getKey().location().toString();
  opcao.setValue(aba.original && daVez === propria);
};
NativeEvents.onEvent("highest", "net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent", comReserva("Every Compat", abaDoEveryCompat));
NativeEvents.onEvent("highest", "net.neoforged.neoforge.client.event.ScreenEvent$Opening", comReserva("Every Compat, volta", devolveAba));
