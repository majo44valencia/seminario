// Página de la demo: manda las observaciones a la API y muestra si la consulta se envía.
// Todo el texto se escribe con textContent, nunca con innerHTML, para que lo que escriba
// el cliente se vea como texto y no se ejecute.
const $ = (id) => document.getElementById(id);
let urlVista = null;

function mostrar(texto, clase) {
  const caja = $('resultado');
  caja.textContent = texto;
  caja.className = clase;
}

function contar() {
  $('contador').textContent = `${$('observaciones').value.length} / 1000`;
}

$('foto').addEventListener('change', () => {
  const archivo = $('foto').files[0];
  if (urlVista) URL.revokeObjectURL(urlVista);
  urlVista = archivo ? URL.createObjectURL(archivo) : null;
  $('vista').hidden = !urlVista;
  if (urlVista) $('vista').src = urlVista;
});

$('observaciones').addEventListener('input', () => { contar(); mostrar('', ''); });

$('analizar').addEventListener('click', async () => {
  const respuesta = await fetch('/api/observaciones', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ observaciones: $('observaciones').value }),
  });
  const datos = await respuesta.json();
  if (datos.se_envia) {
    const que = datos.observaciones ? `con estas observaciones: «${datos.observaciones}»` : 'sin observaciones';
    mostrar(`Listo: la foto se enviaría ${que}`, 'ok');
  } else {
    mostrar(`${datos.error}. La foto no se envía hasta que lo borre.`, 'error');
  }
});

async function cargarEjemplos() {
  const respuesta = await fetch('/api/ejemplos');
  const ejemplos = await respuesta.json();
  for (const texto of ejemplos) {
    const boton = document.createElement('button');
    boton.type = 'button';
    boton.textContent = texto.trim();
    boton.addEventListener('click', () => {
      $('observaciones').value = texto;
      contar();
      mostrar('', '');
    });
    $('ejemplos').append(boton);
  }
}

cargarEjemplos();
