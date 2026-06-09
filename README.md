# 🎸 Afinador de Guitarra i Baix

Afinador cromàtic en temps real per a guitarra i baix elèctric, implementat en Python. Captura àudio del micròfon, detecta la freqüència fonamental mitjançant l'algorisme **HPS (Harmonic Product Spectrum)** amb interpolació parabòlica, i indica per terminal si cal pujar o baixar l'afinació.

```
  E2    82.41 Hz  [obj 82.41 Hz]  [---------█|---------]  ✓  AFINAT
  A2   112.30 Hz  [obj 110.00 Hz] [----------|-█-------]  ↓  BAIXA  (+38.2 cents)
```

---

## Instruments suportats

| Instrument | Cordes |
|------------|--------|
| Guitarra   | E2 · A2 · D3 · G3 · B3 · E4 |
| Baix       | E1 · A1 · D2 · G2 |

---

## Requisits

- Python 3.8+
- PortAudio (llibreria del sistema)

```bash
sudo apt install portaudio19-dev python3-full
```

---

## Instal·lació

```bash
# Clona el repositori
git clone https://github.com/el-teu-usuari/afinador.git
cd afinador

# Crea l'entorn virtual
python3 -m venv venv
source venv/bin/activate

# Instal·la les dependències
pip install -r requirements.txt
```

---

## Ús

```bash
source venv/bin/activate
python afinador.py
```

El programa preguntarà quin instrument vols afinar i començarà a escoltar el micròfon automàticament. Prem **Ctrl+C** per sortir.

---

## Com funciona

1. **Captura d'àudio** — PyAudio llegeix buffers del micròfon a 44100 Hz
2. **Finestra de Hanning** — elimina artefactes als extrems del buffer
3. **FFT** — transforma el senyal al domini de freqüències
4. **HPS (Harmonic Product Spectrum)** — multiplica l'espectre amb versions submostreades per reforçar el fonamental real i eliminar harmònics falsos
5. **Interpolació parabòlica** — millora la resolució de ~10 Hz per bin a ~0.1 Hz
6. **Conversió a cents** — compara la freqüència detectada amb l'objectiu en escala logarítmica

---

## Dependències

| Paquet   | Ús |
|----------|----|
| `numpy`  | FFT, operacions vectorials, finestra de Hanning |
| `pyaudio`| Captura d'àudio del micròfon en temps real |

---

## Limitacions

- El micròfon integrat dels portàtils té resposta pobra per sota de ~80 Hz, cosa que afecta la precisió de les cordes greus del baix (E1, A1). Es recomana una interfície d'àudio USB (p.ex. Behringer UM2) per obtenir millors resultats.

---

## Llicència

MIT © 2026
