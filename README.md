# USB-C Visible Light 3d Scanner

I find myself in need of 3d scanners for a lot of the CAD and simulation I do, so I really need a 3d scanner.

This 3d Scanner works with a projector from TI that projects stripes onto a surface, which are then picked up by the cameras, and the lenses convert that light into focused images for high-quality scans.

Its main computer is going to be an actively cooled Raspberry Pi 5 with 1 GB of RAM.

## Onshape Link

https://cad.onshape.com/documents/d5670cdd6fbdf790a007c3ee/w/471b9de7eb722335152a7088/e/30c5bbdad87f076af552ec50

### CAD:

<img width="785" height="682" alt="Screenshot 2026-12-19 at 3 27 07 PM" src="https://github.com/user-attachments/assets/34e69a93-a6f8-446d-9cee-38e681b29fb1" />

<img width="841" height="687" alt="Screenshot 2026-12-19 at 3 27 31 PM" src="https://github.com/user-attachments/assets/b2d40278-a504-4948-9ec9-36a9136bcc15" />

<img width="732" height="599" alt="Screenshot 2026-12-19 at 3 27 20 PM" src="https://github.com/user-attachments/assets/4a6fca99-1863-4795-983c-ef3b6e10f7be" />


# External Wiring

Raspberry Pi 5 will plug directly into the custom board to transfer signals between them easily, as will the projector. The two cameras connect to the RPi ports. 

The cameras have pins that are wired directly to pin headers on the custom board (shield).

<img width="900" alt="External wiring diagram" src="Images/Wiring_Diagram.png" />


# Images

## PCB Schematic

<img width="1227" height="645" alt="Screenshot 2026-12-18 at 10 53 52 PM" src="https://github.com/user-attachments/assets/b2be9706-359a-44b8-ba8b-e566032cbe1d" />

## F.Cu

<img width="441" height="529" alt="Screenshot 2026-12-18 at 10 56 25 PM" src="https://github.com/user-attachments/assets/c27e710e-b385-42ce-b28e-45ae13303969" />

## In1.Cu

<img width="507" height="550" alt="Screenshot 2026-12-18 at 10 57 16 PM" src="https://github.com/user-attachments/assets/bbd64557-fac5-4c83-b305-14cd5befc27f" />

## In2.Cu

<img width="480" height="567" alt="Screenshot 2026-12-18 at 10 58 16 PM" src="https://github.com/user-attachments/assets/bc1b386c-0051-455a-8154-dcb685b9b292" />

## B.Cu

<img width="427" height="519" alt="Screenshot 2026-12-18 at 10 59 21 PM" src="https://github.com/user-attachments/assets/4eea8e95-d5e8-4a97-8f25-f2a8ee1e4ff1" />

# Reviewer Notes

The Full BOM is $418.14; I will be paying the rest myself, plus tax. I already own silicone, screws, headers, and wire.

The IMU was removed for budget reasons (I don't have so much money)

The build will take a long time due to shipping from China.

Variables in Onshape depend on the projector's pattern, which is TBD.

SW1 and SW2 are hand-soldered, as well as the rest of the pin headers.

The Camera and Projector dimensions are not verified, and the tilt depends on the projector. Onshape is parametric and will be checked when they arrive.

The projector is only 20-30 lumens, so it will not be able to be used outside.

The project is expensive as the projector makes stripe scanning possible, and other cheaper OV9281s don't have a trigger pin. Global shutter so handheld scans don't smear.

The Software contains pattern generation and simulates a fake camera and scanner. FAKE = True runs on a laptop with simulated images; False runs on the actual scanner.

Results from the simulation lead to a 0.074 mm sphere error, about 0.2mm at 5-20 mm/s hand drift, 0.36 s capture, stitching between scans, and a live preview on any device over Wi-Fi.

# Bill of Materials

Full BOM with notes: [BOM.csv](BOM.csv)

| Item | Part | Qty | Unit | Total | Store |
|---|---|---:|---:|---:|---|
| Carrier PCB + assembly | Scanner v1 carrier, 4-layer 64x74mm, 5 PCBs / 2 assembled (Economic, top) | 1 | $80.92 | $80.92 | [JLCPCB](https://github.com/whosthedoctor/USB-C-3D-Scanner/tree/main/JLCPCB) |
| Projector | TI DLPDLCR2000EVM DLP pico projector | 1 | $99.00 | $99.00 | [TI.com](https://www.ti.com/product/DLPDLCR2000EVM/part-details/DLPDLCR2000EVM) |
| Cameras | Arducam B0165 OV9281 1MP mono global shutter, M12, with stock lens | 2 | $41.99 | $83.98 | [Arducam](https://www.arducam.com/ov9281-mipi-1mp-monochrome-global-shutter-camera-module-m12-mount-lens-raspberry-pi.html) |
| GPIO riser | Adafruit 4079 2x20 socket riser | 1 | $1.95 | $1.95 | [DigiKey](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4079/9857019) |
| Carrier header J2 | Adafruit 1992 tall 2x20 female header | 1 | $2.95 | $2.95 | [DigiKey](https://www.digikey.com/en/products/detail/adafruit-industries-llc/1992/6827092) |
| Carrier headers J3/J7 | Adafruit 706 2x23 female header set | 1 | $4.95 | $4.95 | [DigiKey](https://www.digikey.com/en/products/detail/adafruit-industries-llc/706/5629413) |
| Buttons SW1/SW2 | C&K PTS645VL31-2 LFS right-angle tactile | 2 | $0.42 | $0.84 | [DigiKey](https://www.digikey.com/en/products/detail/c-k/PTS645VL31-2-LFS/1146747) |
| Active Cooler | Raspberry Pi 5 Active Cooler | 1 | $5.00 | $5.00 | [DigiKey](https://www.digikey.com/en/products/detail/raspberry-pi/SC1148/21658255) |
| Raspberry Pi 5 1GB | Raspberry Pi 5 1GB (board only) | 1 | $45.00 | $45.00 | [PiShop](https://www.pishop.us/product/raspberry-pi-5-1gb/) |
| microSD | SanDisk Ultra 32GB microSD | 1 | $13.95 | $13.95 | [PiShop](https://www.pishop.us/product/microsd-card-32-gb-class-10-blank/) |
| Power bank | Liquipel Powertek 10000mAh 20W USB-C PD | 1 | $16.88 | $16.88 | [Walmart](https://www.walmart.com/ip/14732407260) |
| Filament | eSUN PETG Basic 1kg black | 1 | $14.24 | $14.24 | [Walmart](https://www.walmart.com/ip/21360009931) |
| Standoffs | Printed PETG standoffs (Pi-carrier 25mm, carrier-projector 8mm) | 8 | $0.00 | $0.00 | Printed |
| Silicone | Neutral-cure silicone | 1 | $0.00 | $0.00 | [Owned](https://labproinc.com/products/dow-dowsil-737-neutral-cure-sealants-silicone-clear-90-ml-tube-737-neut-cure-slt-clr-90ml) |
| Screws/nuts, headers, wire, zip ties | M2.5 screws + nuts, 2.54mm male headers, wire, zip ties | 1 | $0.00 | $0.00 | Owned |
| Calibration target | Printed ChArUco board on flat foam board/acrylic | 1 | $0.00 | $0.00 | [Printed/owned](https://calib.io/pages/camera-calibration-pattern-generator) |
| Shipping/fees | DigiKey: USPS Ground Advantage + est. tariffs | 1 | $7.06 | $7.06 | [DigiKey](https://www.digikey.com/en/help-support/delivery-information/delivery-time-and-cost) |
| Shipping | TI.com 2-day (DHL/FedEx), estimate | 1 | $12.00 | $12.00 | [TI.com](https://www.ti.com/en-us/support/shipping-payment-tax-information) |
| Shipping | Arducam Standard (2-4 weeks, duties unpaid) | 1 | $10.00 | $10.00 | [Arducam](https://www.arducam.com/blog/shipping-tracking/) |
| Shipping | PiShop USPS Priority Mail | 1 | $12.43 | $12.43 | [PiShop](https://www.pishop.us/cart.php) |
| Shipping | Walmart (order under $35) | 1 | $6.99 | $6.99 | [Walmart](https://www.walmart.com/) |
| **TOTAL** |  | | | **$418.14** | |
