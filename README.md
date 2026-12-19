# USB-C Visible Light 3d Scanner

I find myself in need of 3d scanners for a lot of the CAD and simulation I do, so I really need a 3d scanner.

This 3d Scanner works with a projector from TI that projects randomized blue dots onto a surface, which are then picked up by the cameras, and the lenses convert that light into concentrated points for high-quality scans.

Its main computer is going to be an actively cooled Raspberry Pi 5 with 4 GB of RAM.

## Onshape Link

https://cad.onshape.com/documents/d5670cdd6fbdf790a007c3ee/w/471b9de7eb722335152a7088/e/30c5bbdad87f076af552ec50

### CAD:

<img width="785" height="682" alt="Screenshot 2026-12-19 at 3 27 07 PM" src="https://github.com/user-attachments/assets/34e69a93-a6f8-446d-9cee-38e681b29fb1" />

<img width="841" height="687" alt="Screenshot 2026-12-19 at 3 27 31 PM" src="https://github.com/user-attachments/assets/b2d40278-a504-4948-9ec9-36a9136bcc15" />

<img width="732" height="599" alt="Screenshot 2026-12-19 at 3 27 20 PM" src="https://github.com/user-attachments/assets/4a6fca99-1863-4795-983c-ef3b6e10f7be" />


# External Wiring

Raspberry Pi 5 will plug directly into the custom board to transfer signals between them easily, as will the projector. The two cameras connect to the RPi ports. 

The cameras have pins that are wired directly to pin headers on the custom board (shield).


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

The Full BOM is >$500; I will be paying the rest myself, plus tax. I already own silicone, screws, headers, and wire.

The IMU was removed for budget reasons (I don't have so much money)

The build will take a long time due to shipping from China.

Variables in Onshape depend on the projector's pattern, which is TBD.

SW1 and SW2 are hand-soldered, as well as the rest of the pin headers.
