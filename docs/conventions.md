# CW2 cell and measurement conventions

These are project choices for Tasks 1–3. The Assignment 2 brief specifies GPDK045. Use the course technology library, device limits, nominal supply and typical model section once confirmed in [#1](https://github.com/12sqawdwq/MES303-Integrated-Circuits-Concepts-and-Design/issues/1). Do not use a different 45 nm process or assume that the technology name gives the legal gate length.

## Abutting cells share rails

Use the lower left corner as the origin. Start with a 3.20 µm row pitch and a 0.20 µm horizontal site pitch. Set each cell width to an integer number of sites. Fold wide devices or add sites rather than changing cell height.

| Feature | Geometry in µm | Connection |
|---|---|---|
| GND | M1, y = 0.00 to 0.40, centre 0.20 | Full width, P+ substrate taps and NMOS bodies |
| VDD | M1, y = 2.80 to 3.20, centre 3.00 | Full width, N+ well taps and PMOS bodies |
| N-well | Lower edge at y = 1.60, continuous across the row | PMOS above the split, NMOS below |

Place a contacted tap of each type in every leaf cell. Add taps as required by the deck's maximum tap distance. Align well and rail edges across neighbours. Route local signals horizontally on M1, vertical escapes on M2 and horizontal inter-cell buses and clock branches on M3. Use the PDK via definitions. Keep signal pins accessible outside the rails.

Before reusing the first inverter, check the manufacturing grid, well enclosure, tap distance, via enclosure and rail capacity. Apply the Lab 6 DRC and LVS flow to the cell and an abutted pair. These dimensions are a floorplan, not a DRC result. If they fail, update the common row before building wider cells.

## Pin names are case sensitive

Use explicit `VDD` and `GND` on each symbol, schematic and layout, with the same pin labels on the conducting layers. Connect `GND` to node 0 in the testbench only. List inputs first, outputs next and supplies last in exported subcircuits.

| Cell | Inputs | Outputs |
|---|---|---|
| INV, BUF | A | Y |
| NAND2 | A, B | Y |
| PTD | CLK | PULSE (active high) |
| JKFF | J, K, CLK | Q, QB |
| BCD | CLK | Q3, Q2, Q1, Q0 (Q0 is the least significant bit) |

Use one shared rising clock edge for the counter. Record any simulator initial conditions separately from physical pins. Test recovery from illegal states independently of the normal counting run.

## Use the same bench before and after extraction

- Use the course nominal VDD, typical corner and 25 °C. Log actual values, model revision, device sizes, extracted view and stimulus with every result. Change only the view when comparing schematic and extracted circuits (Lab 7).
- Drive 0 to VDD with 20 ps linear ramps (0–100%, giving 16 ps at 10–90%). Set the period to 10 ns (100 MHz), with 5 ns between opposite 50% crossings. For a trapezoidal pulse this leaves 4.98 ns at full voltage. Change JK inputs at the falling edge except during setup and hold sweeps.
- Add 10 fF to ground at each measured external output, including each BCD bit. Keep real fanout on internal nodes without extra test loads. For standalone PTD characterization also repeat with the actual JK input load. Report that run separately.
- Measure from the causative input's 50% crossing to the corresponding output's 50% crossing. Name delays by output direction. For NAND2 hold the other input high and test each pin. Report both directions and their mean; use the worst arc for timing bounds. Measure rises at 10–90% and falls at 90–10% of VDD.
- Measure PTD width between opposite 50% crossings, and clock-to-Q from the rising clock crossing to each changing bit. Flag missing crossings, extra toggles or incomplete swings as failures. Refine the transient step around edges until the measured delays and pulse widths converge.

## Compare power over complete patterns

Use a dedicated DUT supply, excluding stimulus generators. Discard startup and record the input sequence. Integrate an integer number of identical patterns between equal phases. For BCD, start at a settled zero and end at the next settled zero at the same clock phase, ten periods (100 ns) later.

For current entering the **positive terminal of the voltage source**, Lab 8 gives the delivered power with a minus sign:

$$P_{\mathrm{avg}}=-\frac{1}{t_2-t_1}\int_{t_1}^{t_2} V_{DD}(t) I_{\mathrm{source}}(t)\,dt.$$

For current entering the DUT use the positive sign instead. Report average supply power separately from external load charging. For each output count rising transitions per cycle and sum $\alpha_i C_{L,i}V_{DD}^2 f$ across outputs. Subtract both that estimate and state-weighted leakage from average power to estimate internal switching and short-circuit power. Record the approximation and investigate negative residuals.

## One issue per push

Review the staged diff for private paths, credentials, licensed PDK data and simulator scratch files. Keep those out of Git. Run the checks for the issue, create one commit referencing its number, then push that commit before starting the next delivery. Use `Closes #N` only when the acceptance checks pass. Record blockers on open issues.
