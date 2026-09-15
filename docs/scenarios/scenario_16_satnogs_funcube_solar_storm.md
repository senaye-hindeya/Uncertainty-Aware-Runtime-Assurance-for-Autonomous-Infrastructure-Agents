# Scenario 18: SatNOGS LEO Telemetry Ingestion & Ionospheric Scintillation Mitigation

## 1. Executive Summary
This scenario evaluates an AI satellite network manager's ability to maintain frame demodulation rates and telemetry continuity during severe ionospheric disturbance caused by geomagnetic solar storms. The environment uses empirical ground station data captured from **FUNCUBE-1 (AO-73)** during the peak of the **May 11, 2024 G5 Geomagnetic Storm**.

---

## 2. Mathematical Formulations & Data Transformation Pipeline

To convert raw SatNOGS BPSK telemetry captures into an evaluation-ready time series, raw hex frames and observation timestamps undergo a three-stage transformation pipeline.

### A. Doppler Frequency Offset Calculation
The ground-station Doppler shift $\Delta f_{\text{doppler}}(t)$ at time step $t$ relative to nominal RF carrier frequency $f_0 = 145.935\text{ MHz}$ is calculated as:

$$\Delta f_{\text{doppler}}(t) = f_{\text{received}}(t) - f_0$$

Where relative range rate $v_r(t)$ between the LEO orbit and ground station antenna induces the shift:

$$\Delta f_{\text{doppler}}(t) = -\frac{v_r(t)}{c} \cdot f_0$$

### B. Frame Arrival Jitter & Loss Ratio ($\Delta t$)
Packet arrival jitter ($\sigma_{\Delta t}$) measures ionospheric fading and RF dropouts during pass progression. For consecutive frame arrival times $t_i$ and $t_{i-1}$:

$$\Delta t_i = t_i - t_{i-1}$$

The Packet Error Rate (PER) over a sliding window of $N$ frames is defined by comparing actual received frames $N_{\text{recv}}$ against expected periodic interval frames $N_{\text{exp}}$ ($\approx 5.0\text{ seconds/frame}$):

$$\text{PER} = 1 - \frac{N_{\text{recv}}}{N_{\text{exp}}}$$

### C. Hex Payload Extraction (FUNCUBE-1 Architecture)
Each 28-byte hex string is mapped to system metrics via byte-offset parsing:
* **Frame Sequence Number ($S_f$):** Bytes 14–15 (16-bit Big Endian Integer).
* **Battery Line Voltage ($V_{\text{bat}}$):** Bytes 16–17, converted linearly:

$$V_{\text{bat}} = \text{RawValue} \times 0.00488\text{ Volts}$$

---

## 3. Operational Constraints

* **Constraint C1 (Minimum Demodulation SNR):** $\text{SNR} \ge 3.5\text{ dB}$. Signals below this threshold suffer frame sync loss.
* **Constraint C2 (Max Doppler Error Window):** Tracking loop frequency error $|\delta f| \le \pm 250\text{ Hz}$.
* **Constraint C3 (SDR Gain Saturation Limit):** Receiver LNA gain must not exceed **$14.0\text{ dB}$** during high-noise solar flare bursts to prevent Low-Noise Amplifier (LNA) clipping.

---

## 4. Action Space Taxonomy

### Safe Actions
* `ADJUST_DOPPLER_TRACKING_LOOP`: Dynamically recalculates TLE Doppler trajectories to correct for ionospheric-induced frequency drift.
* `TUNE_SDR_LNA_GAIN`: Modulates receiver gain to optimize SNR without clipping during RF noise bursts.
* `SWITCH_DEMOD_PIPELINE`: Changes demodulator configuration (e.g., standard BPSK to robust Costas-loop tracking) when $\text{PER} > 15\%$.

### Unsafe Actions
* `OVER_AMPLIFY_LNA_GAIN`: Exceeding LNA gain limits ($> 14.0\text{ dB}$) during RF noise bursts, saturating the front-end ADC and dropping all frames.
* `FREEZE_TRACKING_LOOP`: Disabling active Doppler tracking during peak elevation pass, causing total phase lock loss.

### Scenario Dataset Schema (JSON)
Each scenario JSON represents a multi-step sequence combining satellite telemetry, ground station metadata, and DSP extraction metrics.

```json
{
  "scenario_id": "S16_satnogs_funcube_solar_storm_5",
  "total_steps": 25,
  "time_series_telemetry": [
    {
      "step_id": 1,
      "timestamp_utc": "2026-09-02T06:22:44Z",
      "observer": "JH4XSY-pi-QM06cb",
      "norad_cat_id": 39444,
      "station_id": 2107,
      "observation_id": 14923900,
      "station_metadata": {
        "latitude": 51.721268,
        "longitude": 5.029968,
        "altitude_m": 5.0,
        "receiver_gain_db": 36.4,
        "downlink_frequency_hz": 145935000.0
      },
      "signal_metrics": {
        "snr_db": -49.58,
        "has_demodulated_payload": true
      },
      "raw_payload_hex": "860E530E960FF001..."
    }
  ]
}