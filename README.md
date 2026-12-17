# Optimisation

Python and Arduino code for automated lab experiments: Chemyx dual‑channel syringe pumps handle the fluidics, a mini spectrometer (Adafruit AS7341) measures the reaction in real time, and Jupyter notebooks tie them together. It is used to study how enzyme concentration affects cargo release from vesicles, including a feedback loop that adjusts flow rates to reach a target initial reaction rate.

Imperial College London – Department of Chemistry.

## Repository contents

| File | Purpose |
|---|---|
| `Enzymatic Reaction.ipynb` | Main workflow: connect hardware, then run a multi‑step, multi‑repeat enzyme‑concentration experiment. |
| `Feedback Loop.ipynb` | Same set‑up, plus a closed‑loop routine that reads the spectrometer, estimates the lag time and initial rate, and adjusts pump flow rates towards a target rate. |
| `system.py` | Experiment logic: pump helpers (`pump_machine`, `Run`, `Stop`, `Pause`, `change_rate`, `change_parameter_pump`) and `one_spects`, which runs the stepped experiment with live plotting and data saving. |
| `dualpump_control.py` | `Pump` class wrapping a Chemyx connection, and `pump_tester` for identifying which port is which pump. |
| `connect.py` | Low‑level serial `Connection` class for Chemyx syringe pumps (adapted from [cukelarter/Chemyx-Syringe-Pump](https://github.com/cukelarter/Chemyx-Syringe-Pump)); also `getOpenPorts`. |
| `adafruit.py` | Python serial interface to the spectrometer: `setUpSerialPort`, `setWhiteLightBrightness`, `setIntegrationTime`, `setGain`, `readAll`. |
| `MiniSpectrometer.ino` | Arduino firmware that drives the AS7341 sensor and LEDs and answers serial commands. |

## Hardware

- 1–2 Chemyx dual‑channel syringe pumps (USB‑serial). The pump baud rate must be set in the pump's *System Settings* and match the code (38400).
- Arduino‑compatible board with an Adafruit AS7341 11‑channel spectrometer and LEDs on pins 5 (fluorescence) and 9 (transmission/white light).
- Microfluidic chip and syringes (the syringe inner diameter must be entered in mm).

## Software requirements

- Python 3 with Jupyter
- `pyserial`, `numpy`, `pandas`, `scipy`, `matplotlib`, `ipython`
- Arduino IDE with the `Adafruit_AS7341` library (to flash `MiniSpectrometer.ino`)

```bash
pip install pyserial numpy pandas scipy matplotlib ipython jupyter
```

## Setup

1. **Flash the spectrometer.** Open `MiniSpectrometer.ino` in the Arduino IDE and upload it. Note the serial port the board appears on.
2. **Find the pump ports.** Edit `getOpenPorts()` in `connect.py` to list your pump serial ports (currently hard‑coded macOS paths such as `/dev/cu.usbserial-11410`; on Windows use e.g. `COM3`). `dualpump_control.py` also opens a connection to the first listed port on import, so at least one port must be listed.
3. **Open a notebook** and run the cells in order:
   - Set `arduinoPort` to the spectrometer's port and call `setUpSerialPort(arduinoPort)`.
   - Set LED brightness, gain and integration time, then call `readAll()` to test.
   - Call `pump_machine()`. For each port it briefly starts/stops the pump and asks whether a pump responded; answer with Enter for yes and name the machine `a` or `b`.
   - Call `change_parameter_pump(...)` with the units, syringe diameter, volume and rate for each pump.

   Pump numbering: `0` = both pumps, `1` = pump 1 (nearest the screen), `2` = pump 2 (nearest the power socket).
4. **Set the data folder.** In the notebook, change `folder_path` (currently under `/Users/`) to where results should be saved; a dated sub‑folder is created automatically.

## Running an experiment

In `Enzymatic Reaction.ipynb`, set the experiment parameters, then call `one_spects(...)`:

- `overall_flow_rate`, `initial_concentration_enzyme`, `initial_concentration_vesicle`, `Final_concentration_vesicle`
- `num_steps` – enzyme concentrations per run; `num_runs` – number of repeats
- `buffer_wash`, `load_chemical_time`, `measuretime` – duration of each phase (s); `sleep_time` – interval between measurements (s)
- `filename`, `folder_name`, `folder_path` – output location

You are prompted for the flow‑rate ratio (pump b / pump a) and the final enzyme concentration for each step. Flow rates are calculated from these concentrations. Each step then cycles through:

1. Buffer wash
2. Change pump flow rates
3. Load reactants and mix on chip
4. Pause pumps and measure

Spectrometer readings are plotted live (515 nm channel by default) and saved per run as `<filename>_<n>.txt` (time and the eight spectral channels F1–F8, comma separated) and `<filename>_<n>.png`.

### Feedback loop

`Feedback Loop.ipynb` uses the same connection steps, then runs background threads that load and plot data, detect the lag time, calculate the initial rate and adjust pump b flow rates until the rate is within an acceptable difference of the target.

## Spectrometer serial protocol

Commands are sent as `<Xvalue>` and the board replies with a text line.

| Command | Meaning |
|---|---|
| `<R>` | Read all channels (415, 445, 480, 515, 555, 590, 630, 680 nm, Clear, NIR) |
| `<T0–255>` | Transmission (white) LED brightness |
| `<F0–255>` | Fluorescence LED brightness |
| `<E ms>` | Integration time (Python clamps to 0–4000) |
| `<G0–10>` | Gain code (0.5× to 512×); `setGain` maps a gain value to the code |
| `<I>` / `<D>` | Instrument info / sensor details |

Python functions parse the replies by fixed character offsets, so they depend on the firmware's message wording.

## Notes

- `connect.py` and the notebooks contain machine‑specific paths and ports; update them before running on a new computer.
- `readAll()` and the setters rely on the serial reply format in `MiniSpectrometer.ino`; changing the firmware's printed text requires updating `adafruit.py`.

## Authors

Nick Brooks, Ziyan Wu, Niall McIntyre (Imperial College London). Pump interface adapted from cukelarter's Chemyx‑Syringe‑Pump.
