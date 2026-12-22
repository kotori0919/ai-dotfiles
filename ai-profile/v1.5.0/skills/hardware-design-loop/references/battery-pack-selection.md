# Battery-pack selection for compact products

Use this workflow when cell substitution affects enclosure fit, charging, or transient power. The output is a sourced part card and an explicit adoption decision, not a capacity-only recommendation.

## 1. Resolve identity before dimensions

1. Open the actual product page and follow its manufacturer/supplier datasheet link. Record manufacturer, complete model/variant, chemistry, series-cell count, protection configuration, document revision, and source URL/hash.
2. Distinguish similar model codes across suppliers, standard/high-rate variants, and single-/multiple-cell packs. Do not combine one variant's current rating with another variant's drawing.
3. Check availability and ordering identity. A downloadable PDF is evidence of a supplier specification, not proof of retail stock, an obtainable sample quantity, or certification.

## 2. Read the assembly drawing, not just the specification table

Extract searchable text first; render the relevant drawing page when signs, arrows, or tolerances are ambiguous:

```sh
pdftotext -layout pack.pdf pack.txt
pdftoppm -f PAGE -l PAGE -singlefile -scale-to 1800 -png pack.pdf drawing
```

Inspect the rendered page with an image-viewing tool. Preserve the original PDF and cite the page in the card.

- Separate bare-cell dimensions, initial inspection dimensions, and finished protected-pack dimensions. A model's nominal size code is not its assembled maximum.
- Apply the actual upper tolerance, including asymmetric tolerances. State axis order explicitly; retain original dimension labels so later rotations are auditable.
- Record whether PCM, tabs, tape, and wrapping are included. Record wires and connectors separately unless the drawing explicitly includes them in the envelope.
- Do not equate an initial or nominal measurement with a maximum. If the finished-pack maximum is absent, keep it UNKNOWN.

## 3. Build a small, typed part card

Include these fields with page references; use UNKNOWN for absent evidence:

- Nominal and minimum capacity, nominal voltage, charge target and its permitted tolerance, discharge cutoff.
- Maximum assembled L/W/T and included protection/wrapping; supplier-specified expansion allowance, if any.
- Standard/maximum charge current and temperature range; required termination current or method.
- Stated maximum discharge current, any separately specified continuous rating, and pulse duration/duty/temperature/SoC conditions.
- PCM overcharge, undervoltage, overcurrent and short-circuit behavior, including relevant delays and recovery behavior.
- Wire gauge, lead length/tolerance, connector and mating MPNs, polarity, and NTC presence.
- Availability, ordering quantity, and certificates actually obtained versus merely offered on request.

Keep cell discharge capability separate from PCM switch current or trip thresholds. A protection board's high current rating does not authorize that current through its cell. Convert C-rates using the capacity basis stated by the supplier, but retain the source C-rate and do not invent a continuous rating, pulse width, or guaranteed low-temperature performance.

## 4. Check the charger and battery-side load together

For a charger programmed by `I = K / R`, calculate all relevant corners using documented limits:

```text
I_min = K_min / (R_nominal * (1 + resistor_tolerance))
I_typ = K_typ / R_nominal
I_max = K_max / (R_nominal * (1 - resistor_tolerance))
```

Use the actual programming equation if different. Check both the battery's allowed charge current and the charger's specified accuracy/operating window. Raising the programming resistor does not establish accuracy below the characterized range. Check charge voltage tolerance, termination behavior, temperature sensing, and charging with system load separately; one passing current comparison does not qualify the combination.

Build the load envelope at the battery terminals, not by adding currents at different voltage rails. For converted rails, account for input-voltage and efficiency corners, converter startup, radio bursts, and simultaneous loads. Mark assumed burst currents as assumptions, not measurements. Preserve UNKNOWN where efficiency, waveform, cold/low-SoC impedance, or protection recovery is unsupported. Check voltage droop and cutoff behavior as well as current limits.

Do not solve a small-cell mismatch by silently exceeding its rating, assuming a PCM trip threshold is usable load current, or operating a charger outside its guaranteed range. Prepare a supported cell or charger alternative while preserving required protection and approval boundaries.

## 5. Place the complete pack in the product

1. Enumerate allowed rotations of the maximum assembled pack. Compare them against the enclosure interior after walls, supports, and required clearances.
2. Reserve lead exits, bend radius, connector engagement, strain relief, NTC attachment, insulation, expansion allowance, and assembly access. Keep proposed allowances separate from supplier tolerances.
3. Re-evaluate the whole stack after a substitution. A smaller battery may not reduce thickness if the module, carrier, connector, or another component controls the height.
4. Treat a slot mismatch as a failure of that allocation, not proof that the whole product cannot fit. Check unused space, another orientation, or a different functional partition before claiming infeasibility.
5. Keep proposed enclosure growth explicit and unadopted until it satisfies the brief or receives the required approval. Do not quietly trade away the size target to accommodate a convenient pack.

## 6. State exactly what is established

Separate these conclusions:

- A primary document exists and its values were inspected.
- A numeric charger-current comparison passes.
- The published pack envelope fits a proposed allocation.
- The exact obtainable pack, harness, charger, and load are qualified together.
- The complete product passes electrical, mechanical, manufacturing, and physical checks.

Do not promote one level into the next. A provisional research preference is not a selected BOM, a manufacturer claim is not an independent measurement, and component-selection permission is not permission to purchase, energize, or wear the product.
