"""Contenido de demostración de las 14 competencias (Tabla 4.5) y encuesta diagnóstica.

IMPORTANTE: son textos breves de demostración escritos para el Trabajo. Recogen recomendaciones
generales y ampliamente aceptadas, pero NO han sido validados por un profesional de salud ni por
un guía de turismo certificado. Antes de cualquier uso con personas deben revisarse y firmarse
(Subsección 4.2.10 de la memoria). Cada competencia tiene una microlección, un caso práctico y
tres preguntas (básica, intermedia, avanzada) con tres opciones. La primera opción de cada
pregunta es la correcta; la aplicación baraja el orden al mostrarla.
"""

CONTENIDO = {
    0: {  # C1 herramientas y trapiche
        "leccion": "Antes de usar el machete, la hoz o el trapiche, revise que las piezas estén firmes y que nada suelto pueda enredarse: mangas anchas, pulseras o cabello largo sin recoger. En el trapiche empuje la caña con el palo de madera, nunca con la mano cerca de los rodillos, y apague la máquina antes de limpiarla o destrabarla. Use guantes y calzado cerrado.",
        "caso": "Un compañero propone destrabar con la mano un atasco de caña mientras el trapiche sigue encendido, solo por un segundo.",
        "preguntas": [
            ("¿Qué se hace antes de destrabar el trapiche?",
             ["Apagarlo y esperar a que se detenga por completo", "Empujar la caña con la mano, muy rápido", "Bajar la velocidad y ponerse guantes gruesos"],
             "Los rodillos pueden atrapar la mano aunque giren despacio. La máquina debe estar apagada y detenida."),
            ("Para alimentar el trapiche con caña, lo más seguro es:",
             ["Usar el palo empujador y mantener las manos lejos de los rodillos", "Empujar con la mano usando guantes de tela", "Vestir ropa suelta para moverse con libertad"],
             "La ropa suelta y las manos cerca de los rodillos son las causas más frecuentes de atrapamiento."),
            ("Al terminar la jornada, ¿cuál es la secuencia segura con el trapiche?",
             ["Apagar, asegurar que no pueda arrancar, esperar a que se detenga y recién limpiar", "Limpiar con la máquina en marcha lenta para ahorrar tiempo", "Apagar y limpiar de inmediato aunque los rodillos aún giren"],
             "Los rodillos siguen girando por inercia; solo se limpia con la máquina detenida y sin posibilidad de arranque."),
        ]},
    1: {  # C2 calor
        "leccion": "Beba agua en pequeños sorbos durante toda la jornada, sin esperar a sentir sed, y descanse a la sombra en las horas de más calor. Use sombrero y ropa liviana de manga larga. El mareo, el dolor de cabeza y los calambres son avisos: pare, tome agua y enfríese. Si hay confusión o la piel está muy caliente y seca, es una emergencia.",
        "caso": "Tras horas cortando caña bajo el sol, un compañero se queja de mareo y dolor de cabeza. Sigue sudando y está consciente.",
        "preguntas": [
            ("¿Cuándo conviene tomar agua en una jornada de calor?",
             ["Con frecuencia y en sorbos pequeños, aunque no sienta sed", "Solo cuando sienta sed", "Al terminar la jornada"],
             "La sed aparece cuando el cuerpo ya perdió agua; hay que beber de forma regular."),
            ("Su compañero está mareado, consciente y sudando. ¿Qué hace primero?",
             ["Llevarlo a la sombra, aflojarle la ropa y darle agua en sorbos", "Pedirle que siga trabajando para terminar la tarea", "Darle licor para que se reanime"],
             "Sacarlo del sol y rehidratarlo es lo primero. El alcohol deshidrata y empeora el cuadro."),
            ("Un trabajador está confuso, con la piel muy caliente y seca. ¿Qué indica?",
             ["Posible golpe de calor: es una emergencia, llame al 123 y enfríelo mientras llega ayuda", "Cansancio normal que se pasa con una siesta", "Deshidratación leve: basta con tomar agua"],
             "La confusión con piel caliente y seca es una señal de alarma. Requiere ayuda médica inmediata."),
        ]},
    2: {  # C3 ergonomía
        "leccion": "Para levantar un bulto, acérquese a la carga, separe los pies, doble las rodillas y mantenga la espalda recta. Levante con las piernas y no gire el tronco mientras carga. Si el peso es grande, pida ayuda o reparta la carga en varios viajes. Lleve la carga cerca del cuerpo y, si usa costal, alterne el hombro.",
        "caso": "Hay que subir bultos pesados de panela a un camión y usted está solo.",
        "preguntas": [
            ("¿Cómo se levanta una carga pesada?",
             ["Doblando las rodillas, con la espalda recta y la carga cerca del cuerpo", "Doblando la espalda con las piernas rectas", "Girando el tronco mientras se levanta"],
             "Las piernas son más fuertes que la espalda; girar con carga lesiona la columna."),
            ("La carga es demasiado pesada para usted solo. Lo más seguro es:",
             ["Pedir ayuda o dividirla en partes", "Levantarla de un tirón para acabar rápido", "Cargarla lejos del cuerpo para no ensuciarse"],
             "Compartir o dividir el peso evita lesiones de espalda."),
            ("Al llevar un costal al hombro en muchos viajes conviene:",
             ["Alternar el hombro, hacer pausas y evitar cargar torcido", "Usar siempre el mismo hombro para acostumbrarse", "Cargar más en cada viaje para hacer menos viajes"],
             "Alternar y descansar reparte el esfuerzo y reduce el dolor y las lesiones acumuladas."),
        ]},
    3: {  # C4 heridas
        "leccion": "Ante una herida que sangra, presione directamente sobre ella con un paño limpio y mantenga la presión sin levantarlo para mirar. Si el paño se empapa, ponga otro encima sin quitar el primero. Las heridas pequeñas se lavan con agua limpia y jabón. No aplique tierra, café ni otras sustancias. Una hemorragia que no cede o una herida profunda necesitan atención médica.",
        "caso": "Un compañero se corta el antebrazo con el machete y la herida sangra con fuerza.",
        "preguntas": [
            ("¿Qué se hace primero ante una herida que sangra?",
             ["Presionar directamente con un paño limpio", "Echarle tierra o café para que coagule", "Dejarla al aire sin tocarla"],
             "La presión directa es la forma más eficaz de frenar el sangrado."),
            ("El paño se empapa de sangre. ¿Qué se hace?",
             ["Poner otro paño encima y seguir presionando", "Quitarlo y poner uno nuevo", "Soltar la presión para revisar la herida"],
             "Quitar el paño arranca el coágulo que se está formando. Se agrega otro encima."),
            ("La herida es profunda y sigue sangrando tras varios minutos de presión. ¿Qué se hace?",
             ["Mantener la presión, pedir ayuda y llamar a emergencias o llevarlo al centro de salud", "Quitar el paño y lavar varias veces con alcohol", "Esperar una hora a ver si para"],
             "Una hemorragia que no cede es una urgencia: se mantiene la presión y se pide ayuda médica."),
        ]},
    4: {  # C5 picaduras
        "leccion": "Ante una picadura de abeja o avispa, retire el aguijón raspando con una tarjeta o la uña, lave con agua y jabón y aplique frío. Vigile señales de alergia grave: dificultad para respirar, hinchazón de cara o labios y mareo; si aparecen, llame a emergencias. Ante una mordedura de serpiente, mantenga la calma y quieta a la persona, inmovilice la parte afectada y llévela de inmediato al centro de salud. No corte, no succione, no aplique torniquete ni sustancias.",
        "caso": "En el cafetal, un jornalero siente un dolor fuerte tras una mordedura en la pierna y cree que fue una serpiente.",
        "preguntas": [
            ("¿Cuál de estas acciones NO se debe hacer ante una mordedura de serpiente?",
             ["Cortar la herida y chupar el veneno", "Mantener quieta a la persona", "Ir de inmediato a un centro de salud"],
             "Cortar o succionar no saca el veneno y agrava la lesión. Se inmoviliza y se traslada."),
            ("Tras la picadura de una abeja, el aguijón quedó clavado. ¿Qué se hace?",
             ["Sacarlo raspando con una tarjeta o la uña", "Apretarlo con los dedos", "Dejarlo hasta que salga solo"],
             "Apretar el aguijón puede inyectar más veneno. Se raspa y se retira rápido."),
            ("Tras una picadura, la persona tiene los labios hinchados y le cuesta respirar. ¿Qué hace?",
             ["Es una posible reacción alérgica grave: llamar a emergencias de inmediato", "Aplicar frío y esperar a ver cómo sigue", "Darle un baño tibio y dejarla dormir"],
             "La dificultad para respirar con hinchazón es una señal de alarma que no puede esperar."),
        ]},
    5: {  # C6 quemaduras
        "leccion": "Ante una quemadura leve, enfríe la zona con agua corriente a temperatura ambiente durante al menos 10 minutos, retire con cuidado anillos o ropa que no estén pegados y cubra con un apósito limpio. No use hielo, mantequilla ni pasta de dientes, y no reviente las ampollas. Las quemaduras grandes, profundas o en la cara, las manos o las articulaciones requieren atención médica urgente.",
        "caso": "En la hornilla, a una persona le salpica miel de caña hirviendo en el antebrazo.",
        "preguntas": [
            ("¿Qué se aplica primero sobre una quemadura leve?",
             ["Agua corriente a temperatura ambiente", "Mantequilla o aceite", "Hielo directamente sobre la piel"],
             "El agua corriente baja la temperatura del tejido. La grasa retiene el calor y el hielo daña la piel."),
            ("¿Qué se hace con las ampollas de una quemadura?",
             ["No reventarlas y cubrirlas con un apósito limpio", "Reventarlas para que drenen", "Frotarlas con pasta de dientes"],
             "La ampolla protege la piel de infecciones; reventarla aumenta el riesgo."),
            ("¿Cuál de estas quemaduras necesita atención médica urgente?",
             ["Una que está en la cara o abarca una zona grande", "Un enrojecimiento leve sin ampollas en el antebrazo", "Una pequeña zona enrojecida del dedo que ya no duele"],
             "Por su ubicación o extensión, las quemaduras de cara y las grandes requieren valoración médica."),
        ]},
    6: {  # C7 señales de alarma
        "leccion": "Hay señales que exigen ayuda inmediata: perder el conocimiento, dificultad para respirar, dolor fuerte en el pecho, hemorragia que no para, convulsiones, confusión repentina y quemaduras extensas. Ante cualquiera, llame a la línea de emergencias 123 o pida a alguien que lo haga, diga dónde está y qué ocurre, y no cuelgue hasta que se lo indiquen. No deje sola a la persona mientras llega la ayuda.",
        "caso": "Un visitante se desploma en el sendero y no responde cuando usted lo llama.",
        "preguntas": [
            ("¿A qué número se llama en Colombia ante una emergencia?",
             ["123", "911", "112"],
             "La línea única de emergencias en Colombia es el 123."),
            ("Una persona no responde y no se mueve. ¿Qué se hace primero?",
             ["Pedir ayuda y llamar a emergencias", "Echarle agua en la cara y esperar", "Moverla a una cama sin revisar nada"],
             "La falta de respuesta es una señal de alarma: se activa la ayuda de inmediato."),
            ("Al llamar a emergencias, ¿qué información es esencial?",
             ["Dónde está, qué le pasó a la persona y su número de teléfono", "Solo cuántos años tiene la persona", "Solo que necesita ayuda, sin decir dónde está"],
             "Sin la ubicación y lo ocurrido, la ayuda no puede llegar ni prepararse."),
        ]},
    7: {  # C8 agroquímicos
        "leccion": "Lea siempre la etiqueta antes de usar un agroquímico: indica la dosis, la protección necesaria y las precauciones. Use guantes, mascarilla adecuada, gafas, ropa de manga larga y botas, y no coma, beba ni fume mientras aplica. Guárdelos en su envase original, bajo llave y lejos de alimentos, niños y animales. No reutilice los envases. Ante una intoxicación, llame a emergencias y lleve la etiqueta.",
        "caso": "Va a fumigar el cultivo y no encuentra la mascarilla; quiere terminar rápido sin ella.",
        "preguntas": [
            ("¿Dónde se guardan los agroquímicos?",
             ["En su envase original, bajo llave y lejos de alimentos y niños", "En botellas de gaseosa para que no se pierdan", "En la cocina, junto a los alimentos"],
             "Un envase sin etiqueta o al alcance de los niños es una causa frecuente de intoxicación."),
            ("Antes de aplicar un producto, lo primero es:",
             ["Leer la etiqueta para conocer la dosis y la protección", "Mezclarlo a ojo con más producto para que rinda", "Aplicarlo sin protección si hace poco viento"],
             "La etiqueta indica cómo usarlo sin riesgo; mezclar a ojo expone a dosis peligrosas."),
            ("A una persona le salpicó el producto en la piel y los ojos. ¿Qué se hace?",
             ["Quitar la ropa contaminada, enjuagar con abundante agua y buscar atención médica con la etiqueta", "Esperar a que se seque", "Limpiar con alcohol"],
             "Enjuagar de inmediato con agua reduce el daño; la etiqueta ayuda al personal de salud."),
        ]},
    8: {  # C9 seguridad visitante
        "leccion": "Antes de salir, revise el sendero: terreno resbaloso, puentes, cercas y animales sueltos. Dé al grupo una charla corta de seguridad, no lleve más personas de las que puede vigilar y tenga definido el punto de salida y la forma de pedir ayuda. Vigile el clima: con lluvia fuerte cambie el recorrido o cancélelo.",
        "caso": "Empieza a llover fuerte cuando el grupo está en un tramo empinado y con barro.",
        "preguntas": [
            ("¿Qué se hace antes de iniciar el recorrido?",
             ["Una charla corta de seguridad y revisar el sendero", "Empezar de inmediato para no perder tiempo", "Dejar que cada visitante recorra por su cuenta"],
             "Revisar el sendero y avisar los riesgos previene la mayoría de los accidentes."),
            ("Llueve fuerte y el sendero se pone resbaloso. ¿Qué se hace?",
             ["Cambiar a una ruta más segura o suspender el recorrido", "Continuar igual para cumplir el horario", "Pedir a los visitantes que corran"],
             "Cumplir el horario nunca justifica poner al grupo en un terreno peligroso."),
            ("¿Qué debe tener definido un guía antes de salir con un grupo?",
             ["Un plan de salida y cómo pedir ayuda si hay un accidente", "El precio de los recuerdos que se venden", "El número de fotos que se tomarán"],
             "Sin plan de salida y de comunicación, una emergencia se vuelve más grave."),
        ]},
    9: {  # C10 atención al visitante
        "leccion": "Reciba al visitante con un saludo amable y pregunte por sus necesidades de alimentación, movilidad y tiempo. Explique con claridad qué incluye la visita, cuánto dura y cuánto cuesta. Escuche las quejas sin discutir, ofrezca una solución posible y cumpla lo que promete. Use un lenguaje sencillo y respetuoso con todas las personas.",
        "caso": "Un visitante se queja porque la visita duró menos de lo que esperaba.",
        "preguntas": [
            ("Al recibir a un grupo, lo primero es:",
             ["Saludar y preguntar qué necesitan", "Cobrar de inmediato", "Mostrar la finca sin explicar nada"],
             "Conocer las necesidades permite adaptar la visita desde el comienzo."),
            ("Un visitante está molesto por algo de la visita. ¿Qué se hace?",
             ["Escucharlo sin interrumpir y ofrecer una solución posible", "Discutir para defender la finca", "Ignorar la queja"],
             "Escuchar y ofrecer una salida convierte la queja en una oportunidad de confianza."),
            ("Para evitar malentendidos sobre la visita conviene:",
             ["Acordar por anticipado qué incluye, cuánto dura y cuánto cuesta", "Decidirlo al terminar", "Cambiarlo según el ánimo del grupo"],
             "Las condiciones claras desde el inicio evitan reclamos al final."),
        ]},
    10: {  # C11 relatos
        "leccion": "Una buena experiencia cuenta una historia con inicio, desarrollo y cierre: de la caña al trapiche y de la hornilla a la panela. Combine ver, probar y participar, y hable con respeto de las personas y las tradiciones del lugar. Adapte el relato al tiempo y al interés del grupo y deje un momento para preguntas.",
        "caso": "Tiene 90 minutos y recibe un grupo con niños y adultos mayores.",
        "preguntas": [
            ("¿Qué hace más atractiva la visita al trapiche?",
             ["Que el visitante vea, pruebe y participe en el proceso", "Que solo escuche una charla larga", "Que mire todo desde lejos"],
             "La participación vuelve memorable la experiencia y ayuda a valorar el trabajo panelero."),
            ("Para organizar el relato de la visita conviene:",
             ["Seguir el recorrido de la caña a la panela, con inicio, desarrollo y cierre", "Contar datos sueltos sin orden", "Repetir lo mismo en cada parada"],
             "Una secuencia clara facilita seguir la historia y recordarla."),
            ("Con un grupo de niños y adultos mayores, ¿qué se ajusta?",
             ["El ritmo, la duración y el esfuerzo de cada actividad", "Nada: es igual para todos", "Solo el precio de la entrada"],
             "Adaptar la actividad al grupo mejora la experiencia y la seguridad."),
        ]},
    11: {  # C12 precio
        "leccion": "Para fijar el precio sume todos los costos: materia prima, mano de obra, empaque, transporte y su tiempo, y agregue un margen que permita seguir produciendo. Compare con el mercado, pero no venda por debajo del costo. Presente el producto limpio, con empaque cuidado y una etiqueta con nombre, origen y datos de contacto.",
        "caso": "Un visitante pide una rebaja por comprar varias panelas.",
        "preguntas": [
            ("¿Qué se incluye al calcular el costo de un producto?",
             ["Materia prima, mano de obra, empaque y transporte", "Solo la materia prima", "Solo el empaque"],
             "Dejar costos por fuera hace que el precio quede por debajo de lo que realmente cuesta producir."),
            ("¿Qué margen conviene agregar al costo?",
             ["Uno que cubra imprevistos y permita seguir produciendo", "Ninguno: vender al costo", "El mayor posible sin mirar el mercado"],
             "Sin margen no hay forma de cubrir imprevistos ni de reinvertir."),
            ("Un cliente pide una rebaja grande por volumen. ¿Qué se hace?",
             ["Ofrecer un descuento que no baje del costo más un margen mínimo", "Aceptar cualquier rebaja con tal de vender", "Subir el precio antes de descontar"],
             "Un descuento solo es sano si el precio final sigue cubriendo los costos."),
        ]},
    12: {  # C13 ambiente
        "leccion": "Separe los residuos en orgánicos, reciclables y peligrosos, y devuelva al suelo como abono los restos orgánicos, como la cachaza, en lugar de quemarlos o arrojarlos a la quebrada. Cuide las fuentes de agua: no vierta residuos ni envases de agroquímicos en ellas. Invite a los visitantes a llevarse su basura y mantenga los senderos limpios.",
        "caso": "Después de la molienda sobran bagazo y cachaza.",
        "preguntas": [
            ("¿Qué se hace con los residuos orgánicos?",
             ["Compostarlos o devolverlos al suelo como abono", "Arrojarlos a la quebrada", "Quemarlos junto al sendero"],
             "El compostaje devuelve nutrientes al suelo y evita contaminar el agua."),
            ("Los envases vacíos de agroquímicos:",
             ["Se manejan como residuos peligrosos y no se reutilizan", "Se reutilizan para guardar agua", "Se queman junto a la quebrada"],
             "Conservan restos del producto: reutilizarlos o quemarlos contamina y puede intoxicar."),
            ("¿Cómo se reduce el impacto de las visitas en la finca?",
             ["Pidiendo a los visitantes que se lleven su basura y marcando los senderos", "Dejando basureros abiertos junto a la quebrada", "No decir nada sobre el cuidado del lugar"],
             "Las normas claras y los senderos marcados protegen el entorno."),
        ]},
    13: {  # C14 formalización
        "leccion": "Ofrecer servicios turísticos de forma permanente exige cumplir requisitos legales, como el registro mercantil y el registro de prestadores turísticos. Quien vende alimentos debe cumplir además las condiciones sanitarias que fije la autoridad de salud. Pregunte en la cámara de comercio o en la alcaldía qué aplica a su caso, porque los requisitos cambian con el tipo de servicio.",
        "caso": "Quiere ofrecer recorridos pagos de forma permanente en su finca.",
        "preguntas": [
            ("Antes de ofrecer recorridos pagos de forma permanente, conviene:",
             ["Informarse sobre los registros y permisos que exige la ley", "No averiguar nada para evitar trámites", "Esperar a que lo visiten las autoridades"],
             "Informarse a tiempo evita sanciones y permite operar con respaldo."),
            ("¿Dónde puede consultar qué registros necesita?",
             ["En la cámara de comercio o en la alcaldía de su municipio", "En una red social, preguntando a desconocidos", "No existe dónde consultarlo"],
             "Las entidades oficiales son la fuente confiable de los requisitos vigentes."),
            ("Si además vende alimentos preparados a los visitantes:",
             ["Debe cumplir las condiciones sanitarias que exija la autoridad de salud", "No necesita nada más", "Solo necesita el permiso verbal del visitante"],
             "La venta de alimentos tiene reglas sanitarias propias, adicionales al registro del negocio."),
        ]},
}

# --------------------------------------------------------------------------
# Encuesta diagnóstica (Anexo C): ítems 7 y 8 son preguntas evaluables (C7 y C4)
# --------------------------------------------------------------------------
ITEM_C7 = ("Si alguien en su finca se desmaya y no responde, ¿qué haría primero?",
           ["Pedir ayuda y llamar a la línea de emergencias 123", "Echarle agua en la cara y esperar a que reaccione",
            "Darle de beber algo para que despierte", "Dejarlo descansar y volver en una hora"])
ITEM_C4 = ("Ante una cortada profunda con machete que sangra mucho, ¿qué haría primero?",
           ["Presionar con un paño limpio sobre la herida", "Echarle tierra o café para que pare",
            "Lavarla varias veces y dejarla al aire", "Esperar a que deje de sangrar sola"])
# La opción correcta es siempre la primera en la definición; el cliente recibe el orden barajado.

AVISO_DEMO = ("Contenido de demostración: no ha sido validado por un profesional de salud ni por un guía "
              "turístico certificado. No sustituye la atención médica.")
