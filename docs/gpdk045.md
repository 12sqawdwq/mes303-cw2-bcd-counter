# GPDK045 environment

**Use the GPDK045 v6.0 kit shared on the school server.** It includes the OpenAccess (OA) library, Spectre models, PVS and Assura decks, and QRC technology files for the typical, rcbest and rcworst corners. A minimal inverter passed DRC, LVS, Quantus extraction and post-layout simulation with it. Do not use the separately configured 45SPCLO technology for the assessed design.

## Tools

| Tool | Version | Verified use |
|---|---|---|
| Virtuoso | IC23.1-64b.ISR17.40 | Batch SKILL, schematic and layout generation |
| Spectre | 23.1.0.802.isr17 | DC and transient simulation |
| PVS | 23.1 | DRC and LVS |
| Quantus | 23.1 | RC extraction with the kit's `qrc/typical` |

The Virtuoso GUI has not been verified, because X11 forwarding does not reach the server yet.

## Set up a project

Keep installation paths, kit files and logs off GitHub. Ask a classmate or the lab administrator for the shared kit path. In a private working directory, create a `cds.lib` that contains only `INCLUDE /path/to/gpdk045_v_6_0/cds.lib`, and set `CDS_Netlisting_Mode=Analog` as the kit's Reference Manual requires. Do not edit the shared kit.

Copy [check_gpdk045.il](../cadence/check_gpdk045.il) to that directory. Run it in a **separate batch process**, because the probe exits Virtuoso:

```sh
virtuoso -nograph -cdslib ./cds.lib -replay ./check_gpdk045.il -log ./probe.log
```

Require both a zero exit status and `CW2 OA PASS` in the log. The probe checks the `gpdk045` library, its technology handle, and read access to the symbol and layout views of `nmos1v` and `pmos1v`. The shared kit passes. Opening a layout master does not prove PCell generation or rule compliance; the inverter below checks those.

## Kit facts

| Check | Value | Source |
|---|---|---|
| Core devices | 1.1 V `nmos1v` and `pmos1v`, models `g45n1svt` and `g45p1svt` | Reference Manual §§11.1, 21 |
| Drawn gate length and width | L ≥ 45 nm, W ≥ 120 nm for both | DRC rules POLY.W.1/2 and OXIDE.W.2.1.1/2.2.1 |
| Model corners | `tt`, `ff`, `ss`, `fs`, `sf`, `mc` in `models/spectre/gpdk045.scs` | Reference Manual §14 |
| Nominal temperature | 25 °C, models valid from −40 to 125 °C | PDK Model Report |

The model report's 40 nm bin limit does not override the 45 nm layout minimum.

The shared kit's version file, release notes, Spectre models, PVS decks and Assura decks have the same SHA-256 hashes as the public copy at `antonio8400/gpdk045_v_6_0` revision `5fcdab9`. The shared kit adds the `qrc` tree, which the public copy lacks.

## Threshold voltages

At TT, 1.1 V and 25 °C, with W = 240 nm, L = 45 nm, bodies tied to sources and |VDS| = 50 mV, the 1.1 V constant-current definition in PDK Model Report §2 (10 nA × W/L = 53.333 nA) gives Vthn = +0.36573 V and Vthp = −0.40474 V. The 100 nA coefficient in the same report applies to the 1.8 V devices.

## Inverter sizing: DC and delay symmetry differ

Hold Wn at 240 nm and both lengths at 45 nm. A 1 mV input sweep puts the 0.55 V switching point between Wp/Wn = 2.5 and 3.0. Equal propagation delays need a much narrower PMOS. On the [transient bench](conventions.md) (10 fF load, 20 ps linear edges, 10 ns period, second cycle, 50% crossings), the delay difference changes sign between Wp = 440 and 460 nm:

| Wp (nm) | tPHL (ps) | tPLH (ps) | tPHL − tPLH (ps) |
|---:|---:|---:|---:|
| 420 | 51.952 | 54.750 | −2.798 |
| 440 | 52.050 | 52.676 | −0.626 |
| 460 | 52.148 | 50.777 | +1.371 |
| 480 | 52.245 | 49.032 | +3.213 |
| 500 | 52.343 | 47.423 | +4.920 |
| 600 | 52.826 | 40.588 | +12.238 |
| 720 | 53.398 | 34.966 | +18.432 |

Halving the maximum time step from 1 ps to 0.5 ps changed the timing values by at most 0.0053 ps. These sweeps used the Liberate example copy of the same `gpdk045.scs` models. The inverter below repeats Wp = 450 nm with the shared kit.

## Inverter through the full flow

The inverter uses Wn = 240 nm, Wp = 450 nm and L = 45 nm, with pins A, Y, VDD and GND. Its layout is 1.60 × 3.20 µm (8 sites, following [conventions](conventions.md)), built from kit PCells and technology vias.

- PVS DRC reports 0 results. The first layout had 20 CONT.SP.2 violations in the two tap contact arrays, fixed by widening their spacing.
- PVS LVS reports MATCH: 4 pins, 2 devices, no parameter mismatches.
- Quantus with `qrc/typical` exits 0 without errors. It warns AGDSEXT-30124 because no optional properties file is supplied.
- Spectre post-layout simulation exits 0. It warns SFE-103 twice because the models ignore `fw`, which equals W in this netlist.

Same bench, TT, 1.1 V, 25 °C, second cycle. Rise and fall times use 10–90% of VDD. Power is the average DUT supply power.

| Metric | Schematic | Post-layout | Change |
|---|---:|---:|---:|
| tPHL (ps) | 52.099 | 60.624 | +16.4% |
| tPLH (ps) | 51.706 | 49.578 | −4.1% |
| Rise time (ps) | 92.181 | 87.002 | −5.6% |
| Fall time (ps) | 89.940 | 105.603 | +17.4% |
| Power (µW) | 1.28037 | 1.31884 | +3.0% |

The switching charge on the 10 fF load alone is 10 fF × (1.1 V)² × 100 MHz = 1.21 µW. Device and wiring capacitance and short-circuit current account for the rest. Extraction slows the falling output and leaves the schematic sizing asymmetric by about 11 ps. Task 1 should re-balance Wp against the post-layout delays.
