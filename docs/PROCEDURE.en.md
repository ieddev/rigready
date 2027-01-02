# RigReady manual

You need: your transceiver, a USB cable to the computer and an antenna or dummy load.

## Starting

RigReady opens in its own window. If that is not possible it opens in the browser; on Windows you can also choose that yourself in the
Start menu (*RigReady (in the browser)*). Choose Dutch, English or German at the top right. Light or dark follows your system. To
look around without a transceiver, choose *RigReady (example without a rig)* in the Start menu, or type `rigready --demo` on Linux.
The example never searches for your own transceiver. An orange bar stays at the top; *Find my real transceiver* takes you to the normal RigReady.

On Linux you need the `.deb` file. The Windows version sometimes starts there too, through Wine, but then it cannot find your transceiver;
RigReady says so at the top of the screen.

## 1 Goal

First choose what you want to do, then with which program. In this version: FT8 or FT4 with WSJT-X, JTDX, MSHV,
WS (formerly WSJT-X Improved) or WSJT-Z. You see which of them are on this computer. The choices marked *later* do not work yet. You can always choose another program:
click *Goal* at the top. WSJT-X and WSJT-Z keep their settings in the same place, so what you enter in one also counts in the other.
On Windows, RigReady looks in the usual places and at the shortcuts on your desktop and in the Start menu. If it says *not found* although you
have the program, start it for a moment or simply choose it: the rest works the same. MSHV has no fixed folder.
If you do not have the program yet, click *Download* next to *not found*: the download page of its maker opens in your browser. That does not choose the
program yet; click the rest of the tile for that.

For **JS8** you choose JS8Call. For **Hell, PSK and RTTY** (and the other digital modes) you choose Fldigi. Your transceiver is then in USB with
sound from the computer, as for FT8, so RigReady checks the same menus.

For **KOGGE** you choose KOGGE Chat, a program to chat in free text. It is a Windows program and still a beta. On Linux it runs in Wine. RigReady checks the same menus for it as
for FT8. The version number in the name of the file changes, so the link goes to the download page.

For **SSTV** you choose MMSSTV or YONIQ on Windows, and QSSTV on Linux. YONIQ is usually installed over MMSSTV; RigReady
then only sees YONIQ. If you choose another goal, the transceiver that was found stays, but you start again at the menus and the tests,
because those differ per goal.

For **Packet** (chat, BBS and APRS) you choose AX25Chat, on Windows or Linux. It is only in Dutch. If you do not have it yet, there is a link to the
download page. AX25Chat on a Raspberry Pi is set up on the Pi itself, not with RigReady.

## 2 Connection

The port of your transceiver can be used by only one program at a time. If a program is running that may occupy the port, such as Ham
Radio Deluxe, RigReady names it. Close it first. RigReady never closes a program itself.

**Only your FT8 program** is the simplest choice. If you use **Ham Radio Deluxe** (HRD, Windows only), HRD keeps the port and your FT8
program goes through HRD. RigReady still does steps 3 to 5 itself, with HRD closed: that way it can read your menus and test safely.
On the last page you open HRD.

**AX25Chat** cannot go through HRD: it controls the transceiver itself, with Hamlib. If AX25Chat is still open, RigReady names it. Close it before you
search.

**JS8Call** can go through HRD too. **Fldigi** cannot, but it can go through **flrig**. With *flrig* you set up flrig together
with Fldigi from scratch; then keep it closed until the last page. *Only Fldigi* is simpler.

**Does flrig or CAT4OM already work?** Choose *Through flrig, which already works* or *Through CAT4OM, which already works*. That program then stays open. See
*Through flrig or CAT4OM that already works* below.

**KOGGE Chat** cannot go through HRD: it controls the transceiver itself and keeps the COM port occupied as long as it runs. Close it before you search.

**MMSSTV** can go through HRD too. **YONIQ** cannot: it controls the transceiver through OmniRig, and OmniRig wants the port for itself. So do
not use OmniRig and HRD at the same time.

## 3 Find my rig

Switch the transceiver on and connect an antenna or dummy load: some transceivers transmit very briefly when a program opens the port.
RigReady tries the known rigs and speeds on every USB port (on Windows also on a COM port inside the computer) and stops after a minute and a half. Then you see the transceiver, the port, the
speed and the sound card. If there are more transceivers, you choose one.

- **Port is in use:** close the program that is named and click *Search again*.
- **Interface without a transceiver (SCU-17):** an SCU-17 has the same USB chip as an FT-991A. Only the lack of an answer tells RigReady that there is no transceiver on it.
  So it tries the ports in turn, and your transceiver does not have to wait. You can leave the interface connected.
- **That is the one, continue:** if your transceiver was found while RigReady is still trying other ports, you do not have to wait for that.
- **Port does not respond:** a USB device held up the search and RigReady skipped it. If it is not your transceiver, unplug it and search again.
- **Yaesu HRI-200 (WIRES-X):** RigReady recognises this box by its name and sends nothing to it, because another transceiver hangs on it. You can leave it connected.
- **No transceiver found:** you see what was found. Check that the transceiver is on and that the driver is installed.
- **Only a sound card (SignaLink):** a SignaLink takes care of the sound and of transmitting, but not of control (CAT). Connect the CAT cable of your transceiver
  too. On Windows that may also be a COM port inside the computer. Without CAT, RigReady does not set up your transceiver, but it tells how to use WSJT-X, JTDX,
  JS8Call or MSHV all the same.
- **See what we tried:** every attempt, with the answer of your transceiver or the computer. Useful to send along.
- **Something went wrong in RigReady itself:** our mistake, not your transceiver. Click *Send the details* so we can fix it.
- **Which transceiver is it?** The FT-817, 818, 857 and 897 give the computer the same answer. Choose the one you have. They have no USB of their own;
  you need an interface with CAT and sound for them, such as an SCU-17.
- **Yaesu FT-710:** see *Yaesu FT-710* below for connecting it and its settings.
- **Yaesu FTDX101D and FTDX101MP:** see *Yaesu FTDX101D and FTDX101MP* below for connecting them and their settings.
- **Icom IC-7300MK2:** see *Icom IC-7300MK2* below for connecting it and its settings.
- **Icom IC-7610:** see *Icom IC-7610* below for connecting it and its settings.
- **Xiegu G90:** has no USB of its own; read *Xiegu G90* below before you connect the cable.
- **DigiRig:** RigReady sees the DigiRig, but not which transceiver is on it. An FT-817, 818, 857 or 897 with a CAT cable you choose yourself, see *An FT-817, 818, 857 or 897 on a
  DigiRig or microHAM*. For packet and SSTV you choose the transceiver yourself, see *A transceiver without
  CAT on a DigiRig*. A transceiver that only does FM is not suitable for FT8 on the usual frequencies.
- **AIOC:** RigReady sees that too, but not which handheld is on it. It does not try CAT there, because that may key the handheld for a moment.
  Choose packet and point out your transceiver yourself, see *A handheld on an AIOC*.
- **Probably of this rig:** Windows did not tell which transceiver the sound card belongs to. It is the only one, so it is nearly always right.
  If your transceiver has a separate cable for control and there are more sound cards, you can choose the right one yourself.
- **Does your interface transmit by itself, like a SignaLink?** RigReady asks this if your transceiver has a separate cable for control. A SignaLink keys the
  transceiver as soon as sound comes from the computer, but to the computer it looks like any other sound card. Choose *Yes* for a SignaLink or another interface
  that keys on sound: the test then only plays the tone, and your program gets PTT on VOX, or *PTT OFF* in MSHV. The frequency still goes through CAT, except in
  MMSSTV and YONIQ: those use CAT to transmit as well, so there CAT stays off. If you do not know, choose *No*; you can change it later.
  For AX25Chat RigReady does not ask this, because that cannot use CAT for the frequency only.

### Choosing your transceiver and port yourself

RigReady always searches by itself first. If it finds nothing, *I know which transceiver and port it is* appears below the message. Choose your transceiver and the port there, and click *Try this transceiver*.
RigReady then only tries that port, at all speeds that go with the transceiver.

- **Not sure about the port?** Do not just try one: on a wrong port a transceiver may transmit for a moment. First connect an antenna or dummy load. On Windows you see the
  ports in Device Manager: unplug the cable and see which one disappears.
- **Which transceivers:** all that RigReady knows, and also those of Kenwood (such as the TS-480, TS-590 and TS-890), Elecraft (K2, K3, K4, KX2, KX3), Icom (such as the IC-7000, IC-7700 and IC-7800) and Xiegu. They work through Hamlib.
- **Which not:** transceivers that RigReady cannot safely make transmit and stop, such as the IC-706, IC-718, IC-756PRO and older Yaesus. If yours is missing, click *Ask us for help*.
- **DigiRig, microHAM and other virtual ports:** RTS stays off there, because it can make the transceiver transmit.
- **Icom and Xiegu:** the CI-V address must still be the factory one.
- **Menus:** RigReady cannot check the menus of a transceiver that it does not know yet.
- **No data mode:** if Hamlib knows no data mode for your transceiver, the card says *Mode: None*. Then put the transceiver in USB yourself.

Tried with simulated transceivers (TS-590SG, IC-7000, FT-991A and FT-857), not yet with a real one.

## 4 Menus

RigReady reads the menus that matter for FT8, SSTV or packet. What must change is at the top in orange, with the reason. Change it on your transceiver and
click *Read again*. *From the manual* means: not yet compared with a real transceiver.

RigReady does not change menus itself. There is one exception inside Hamlib, the helper program that is also in WSJT-X: with the FT-991
and FT-991A it sets menu 032 CAT TOT to 100 ms.

Some menus cannot be read by the computer, for example on the FT-817, 818, 857 and 897. Then it says *check yourself*. Check them on the transceiver before you test.
*Test control* does show whether DIG MODE (menu 26 of the FT-817 and 818, menu 038 of the FT-897) is right: it should say *DIG (USER-U)*, not *DIG (RTTY)*.

### Buttons outside the menu

Buttons on the screen or the front of your transceiver matter too. RigReady reads them on the FT-991, FT-991A, FTDX3000, FT-710, FTDX101D/MP, IC-7300, IC-7300MK2, IC-7610 and IC-9700, and only if the transceiver is in
DATA-USB, DATA-LSB, USB-D or LSB-D. In another mode RigReady asks you to set that first. RigReady does not change them.
For packet and SSTV in FM-D, RigReady reads a list of its own on the IC-9700: FILTER on FIL1, and TSQL, TONE, DUP, NR, AN and VOX off. P.AMP, ATT and MONI are free.
With TSQL on you receive no packet, and with DUP on you transmit on another frequency. On the other transceivers the buttons for FM are not read yet. If your transceiver does not answer for a button, it says *check yourself*.

| Yaesu | Icom | Advice | Why |
|---|---|---|---|
| WIDTH | FILTER (BW) | 3000 Hz (Icom and FT-710: or wider, FTDX3000: 2400 Hz) | Narrower leaves out stations. Fine for a moment, if one strong station bothers you |
| R.FIL (FTDX101) | | 3 kHz or 12 kHz | Comes before WIDTH; narrower leaves out stations |
| NAR | | OFF | Switches to a narrow filter |
| DNR | NR | OFF | Noise reduction for speech distorts digital signals |
| DNF | AN (auto notch) | OFF | Takes a digital signal for a whistle and removes it |
| NOTCH | MN (manual notch) | OFF | Cuts a piece out of the reception |
| CONTOUR | | OFF | Shapes the sound for speech |
| PROC | | OFF | Makes your signal wide and distorted |
| VOX | VOX | OFF | Otherwise the transceiver may start transmitting at any sound |
| MIC EQ | | OFF | Equalizer for the microphone |
| NB | NB | your choice, preferably off | Only helps against ticking interference |
| AGC | AGC | your choice, preferably FAST | After a strong station you soon hear the weak ones again |
| IPO | P.AMP | your choice | Preamplifier: usually not needed low on HF; higher up and on VHF/UHF it can help |
| ATT | ATT | your choice, normally off | Only on if strong stations overload the receiver |
| MONI | MONI | your choice | On: you hear what you transmit |

RigReady shows in small print above each one where to find it. On the FT-991(A) they are behind *F(M-LIST)*. On the IC-7300 and IC-9700 NB, NR and NOTCH have their own key (NOTCH goes
through AN, MN and off). The rest is behind *FUNCTION*. On the FT-710, DNR, NAR, NB and VOX have
their own key; DNF, AGC, IPO and ATT are at the bottom of the screen. On the FTDX101, WIDTH, NOTCH and CONTOUR are knobs,
DNR, DNF, NB, MONI and VOX have their own key, and ATT, IPO, R.FIL and AGC are at the bottom of the screen. On the IC-7610 NR and NB have their own key, NOTCH and MONI are on the screen behind *MENU*, and ATT, P.AMP, AGC and VOX are among the *Multi-function* keys on the screen. COMP of an Icom is not in the list: it cannot be switched in USB-D. For the filter width on the Icom, touch the filter icon (FIL) for a second and choose *BW*.

### Data from ied.nl

Which menus matter, and at which speed a transceiver worked for others, RigReady gets from ied.nl when it starts and then every day. So a transceiver or menu can be added
without a new version. Without internet it uses the last list it got, or the built-in one. Only the version, Windows or Linux, and a random number are sent along, to count how
many people use RigReady. *About* shows which list you have.

## 5 Test

1. **Control** reads the frequency and the mode. For FT8 the transceiver must be on USB-D (Icom) or DATA-USB (Yaesu).
   For packet it is FM-D or DATA-FM on 2 m and 70 cm (PKT on an FT-817, 818, 857 or 897), and USB-D or DATA-USB on HF.
   For SSTV it depends on the band: LSB-D or DATA-LSB on 80 and 40 metres, USB-D or DATA-USB on the higher HF bands, and from 28 MHz up
   also FM-D or DATA-FM (usual on 144.500 MHz).
2. **Receive** listens for 10 seconds. The level is about that of the meter in WSJT-X. From 15 to 70 dB is fine; around 30 dB with only noise
   is best. In FM with the squelch open (packet, SSTV on 2 m) the noise is much louder: there, up to 76 dB is fine.
   Above that it still works, but with little room for strong stations; from 80 dB, or if the sound keeps hitting the limit, it is too
   loud. First lower the level in the menu of your transceiver (on a Yaesu often DATA OUT LEVEL). If that is low already, lower the input volume in
   Windows: Windows+R, `mmsys.cpl`, tab *Recording*, double-click the sound card of your transceiver, tab *Levels*.
3. **Transmit** makes the transceiver transmit a 1500 Hz tone for 2 seconds, on the frequency it is on. This is only possible if you
   tick the box, the transceiver is in the right mode, the frequency is in an amateur band and there is a sound card. The command to stop is
   given beforehand, so the transceiver also stops if RigReady is closed halfway. If RigReady says it is not sure that the transceiver has
   stopped, look at the transceiver and switch it off if necessary.
   If the control drops out while transmitting, RigReady stops the tone and gives the command to stop once more. The tone never lasts longer than 8 seconds.
   One cause may be radio waves on the cables: try less power, a dummy load or a ferrite core around the CAT cable. If your interface transmits by itself as soon
   as there is sound, such as a SignaLink, answer *Yes* to that question in step 3.
   If you chose *Yes* there, RigReady only plays the tone for 2 seconds and gives no command to transmit. Afterwards it asks your transceiver whether it has stopped.
   If the transceiver does not transmit, watch the PTT light of the interface: if it stays off, too little sound comes from the computer; if it lights up, look at the
   cable to the transceiver and the jumpers. If it transmits without power, turn up the TX knob of the interface.
   The tone is about as loud as the sound of Fldigi. If the transceiver transmits without power, turn up the output volume of the sound card in Windows
   (Windows+R, `mmsys.cpl`, tab *Playback*, double-click the sound card of your transceiver, tab *Levels*) and check in the Volume mixer that RigReady is
   not turned down or muted. During the test the ALC meter may move. With the FT-991(A), FTDX3000, IC-7300 and IC-9700, RigReady also reads the power meter and the ALC while transmitting. The power meter
   is shown with the result, and everything goes into the log if you report a problem.
   If you see no power yourself but RigReady does, check that the meter on your transceiver is set to PO, and that a separate meter is on the right antenna connector.
   **FT-991 and FT-991A:** if the ALC stays at zero in DATA-USB and there is little or no power, while plain USB does work, turn up *DT GAIN*: press
   *F (M-LIST)*, go to *DT GAIN* with *FWD* or *BACK*, touch *DT GAIN* and turn *MULTI*. That is the input level in DATA. RigReady cannot read it. Turn until the ALC just moves.
   If there is a power amplifier behind your transceiver, put it on standby during the test. Set the transmit level afterwards in the program you are going to use.

### Audio enhancements in Windows

Windows can process the sound itself, in Windows 11 for example with Voice Clarity. That is meant for speech and music, and it can make the signal of your
transceiver very soft or remove it. With FT8 and FT4 you do not always notice: strong stations come in normally, while you miss weak ones.

On Windows, RigReady reads whether Audio enhancements are off for the sound card of your transceiver. If they are on, or if you never chose anything, you see
a warning in step 5 and on the card, even if the level is good. *Open Input in Windows* and *Open Output in Windows* take you to the page of your sound card (or to *Sound* if that fails); *Look again* reads the setting once
more. Switch Audio enhancements off first and only then adjust the level: without the filter it can be much higher. If RigReady finds no filter
for your sound card, there is no warning. In Windows 11 23H2, for example, the microphone often has no such choice; since 24H2 Voice Clarity is part of Windows. This does not concern Linux.

Switch it off for the sound card of your transceiver, for the input (receive) and for the output (transmit):

- **Windows 11:** *Settings*, *System*, *Sound*. Under *Input*, click the sound card of your transceiver, often *USB Audio CODEC*, and set *Audio enhancements* to
  off. Do the same under *Output*.
- **Windows 10 and 11:** press Windows+R, type `mmsys.cpl` and press Enter. On the tab *Recording*, double-click the sound card of your transceiver. On the tab
  *Enhancements* or *Advanced*, switch the enhancements off. Do the same on the tab *Playback*. If there is no such choice, this card has no enhancements.

Then test again. RigReady does not change this setting itself. If you plug the transceiver into another USB port, check it again: Windows often sees it as a new
sound card and switches Audio enhancements on again.

### Skipping tests

You may skip tests. The card then says what has not been tested yet. If your transceiver did transmit but you have not answered *Did your transceiver transmit?* yet,
that question is on the card too. Without an answer the transmit test does not count and you cannot share.

### Sharing what worked

If you saw the transceiver transmit with power, step 5 shows *Your … works!* at the top for FT8 and SSTV, with the button *Share my …* and what is and is not sent.
Nothing is sent before you click that button, and you may skip it. If all tests are good, RigReady goes on to step 6 after sharing, with the thanks at the top.
*See what is sent along* shows everything: transceiver, speed, mode, sound card, USB chip without serial number, menu settings that were read, your program, versions and the random
number. You can enter the firmware of your transceiver there; that is then sent too. For packet, RigReady only says that your
transceiver works: AX25Chat asks you to share it, at the top of its tab *Set*, and there too nothing is sent before you click.

**On the list of participants.** Above the share button is an empty field for your call sign. If you enter it, it will be shown with your transceiver on
the list of participants on ied.nl, for everyone to read, after the maker has checked it. Leave the field empty and your call sign is not sent; your test
counts just the same. RigReady leaves out `/P` and the like. RigReady does not store your call sign; for a next transceiver you enter it again. Did you
share before, or do you want to be taken off the list? Send a message with the contact form on ied.nl.

**Skipped it?** RigReady then asks once more at the next start, at step 1. *Share my …* sends what worked last time, without testing again. After *No, thanks*,
or if you close RigReady, the question about that test does not come back. Until then the result is only on your own computer.

**No answer from ied.nl.** RigReady waits 45 seconds. If no answer comes, it probably did arrive, and RigReady says so. Sharing again is fine: you only count
once. If it says that sharing failed, there was no connection or the server refused it; try again later.

**Testing again.** If a newer version reads more menus of a transceiver you shared before, RigReady asks once, at step 1, whether you want to test again. *Test again*
has your goal and program ready; sharing is still up to you afterwards. After *Not now* the question does not come back, until a later version reads still more menus.
RigReady remembers which transceiver you shared only on your own computer.

## 6 Done

The card uses the same words as the program you chose (*File*, *Settings*). Most values are chosen from a list there. *Print or save as PDF* keeps the card. Close RigReady before
you click *Test CAT* in your program.

MSHV is different: there you fill in two windows from the menu *Options*, and the order matters. Choose the port last. The card for MSHV
comes from the source code of that program and has not been tested with a real transceiver yet; the card says so too.

On Linux the port is called `/dev/ttyUSB0`, for example. That number can change when you plug the cable in again, so the card also gives the fixed name.

If the transmit test was good (*Yes, with power*), the card is followed by *Done testing? Going on the air*: disconnect the dummy load and connect your antenna (never while the
transceiver transmits), set the power back, switch an amplifier on only once everything works without it, and check receiving and transmitting in your program.

### JS8Call

Everything is in *File*, *Settings*. The tab *Radio* has two tabs of its own: *CAT Control* for the port and *Rig Options* for transmitting.

- **PTT Method** on CAT makes the transceiver transmit through the USB cable. **Mode** on Data/Pkt puts it in USB-D or DATA-USB. **Split Operation** on
  Fake It shifts the frequency a little while transmitting, so that the tone always fits the filter.
- **Modulation Soundcard** on the tab *Audio* is the sound card of your transceiver. Leave the other sound cards on that tab as they are.
- **Clock:** that of your computer may be off by 2 seconds at most.
- **Frequencies:** among others 3.578, 7.078, 10.130, 14.078, 28.078, 50.318 and 144.178 MHz.
- **Transmit level:** the slider at the far right of the main window has no name. JS8Call transmits for long periods, so use half the power at most.

Do not use JS8Call and WSJT-X on the same transceiver at the same time. The card comes from the source code of JS8Call 3.0.3 and has not been tested
with a real transceiver yet.

### Fldigi: Hell, PSK, RTTY

Everything is in *Configure*, *Config Dialog*. On the left is a list of pages. At the end, click *Save*.

- **Rig** comes first, because Fldigi then fills in values itself. Behind the name it says how well Hamlib knows the transceiver, such as *(Stable)*.
- **PTT via Hamlib command** makes the transceiver transmit through the USB cable.
- **RTS/CTS flow control** is on for transceivers that wait for it, such as the FT-991A. If yours only answered without it, the card has *RTS +12* on.
  For Icom, *RTS +12* and *DTR +12* stay off: if the menu USB SEND is set to RTS or DTR, the transceiver would transmit at once.
- **Sideband** on Rig mode: Fldigi takes over from the transceiver whether it is USB or LSB.
- **Use Hamlib** and then *Initialize* makes the connection. If *Initialize* turns grey, it worked. If the tick disappears, it did not.
- **Capture** and **Playback** are the sound card of your transceiver.

Fldigi does not change the mode of your transceiver. Choose USB-D or DATA-USB yourself, on every band.

**Hell 105** is called *FSK Hell-105* in Fldigi, under *Op Mode*, *Hell*. Both stations must use USB, otherwise the picture is wrong. Look for other
Hell stations around 14.063 MHz, and also on 3.578 to 3.586, 7.080 to 7.090 and 10.137 to 10.144 MHz. You set the transmit level in dB at the
bottom right of the main window.

### Fldigi through flrig

flrig is a free program by the same maker. It holds the port of your transceiver, and Fldigi asks flrig for the frequency and to transmit.

- **Rig, port, Baud:** choose the transceiver first. If the port is not in the list, click *Update*. Then click *Init*.
- **RTS +12 v** and **DTR +12 v:** flrig turns these on itself for the IC-9700 and IC-705, among others. Turn them off: if the menu USB SEND is set to RTS
  or DTR, the transceiver would transmit at once.
- **PTT on CAT Serial Port: CAT** (tab *PTT-Generic*) makes the transceiver transmit through the USB cable.
- **Use Hamlib** in Fldigi must be off, otherwise two programs want the same port.
- **Addr** and **Port** (127.0.0.1 and 12345) are right already if flrig runs on the same computer.

**flrig changes menus itself.** When it connects, it sets the settings for VOX (transmitting by your voice) to its own values, among others the VOX delay of
the IC-7300 and menu 142 of the FT-991A. RigReady never does that. If you use VOX, check those settings afterwards.

The cards for Fldigi and flrig were tried with a simulated IC-7300 and FT-991A, not yet with a real transceiver.

### KOGGE Chat

Everything is in *Settings*, on the tabs *Radio* and *Audio*. KOGGE Chat exists in Dutch, English and German; the card uses the names in the language of RigReady.

- **Make and Model** come first; KOGGE Chat then fills in part of the rest itself. If your transceiver is not there, it can go through
  Hamlib (rigctld). RigReady does not help with that yet.
- **COM port, Baud rate and CI-V address** (Icom only) you compare with the card. The baud rate must be the same as in your transceiver. The card shows the CI-V address from the factory, 94 for the IC-7300 and A2 for the
  IC-9700. If you changed it on your transceiver, enter that address.
- **PTT method** on CAT command makes the transceiver transmit through the USB cable.
- **Audio input and Audio output** are the sound card of your transceiver, not that of your laptop.
- **Data mode (USB-D / DATA-U)** should be on. Your transceiver is in USB-D or DATA-USB on every band, also on 2 m and 70 cm.
- **Frequencies:** among others 3.581, 7.051, 10.133, 14.083, 28.083, 50.320, 144.180 and 432.070 MHz. You transmit 1000 to 1480 Hz above that.
- **Power:** start with 5 to 10 watts.

**On Linux** KOGGE Chat runs in Wine. RigReady itself is used there as a normal Linux program, not in Wine.

- **COM port:** Wine gives the ports numbers of its own. `/dev/ttyUSB0` is called COM33 or COM2 there, for example. RigReady reads that number from Wine and puts it on the card.
- **Wine does not know the port yet:** Wine only gives out the numbers when it starts. Connect the transceiver, open KOGGE Chat, close it again and click Back and then Continue in RigReady.
- **The number changes:** Wine counts the ports when it starts. If you connect or remove a DigiRig, for example, your transceiver may get another
  number. Then look at the card again.
- **Two numbers on the card** (COM1 / COM34): then a number has been fixed in Wine already. Both work, choose one.
- **Fixing the number** is possible too, if you like. Find the name of your transceiver with `ls /dev/serial/by-id/` and give it a fixed number that
  is still free, for example COM50. Put that name in place of `usb-...`. First close all programs in Wine.
  ```
  wine reg add 'HKLM\Software\Wine\Ports' /v COM50 /d /dev/serial/by-id/usb-... /f
  ```
  Do not use `/dev/ttyUSB0` here: that name may belong to another device later, for example your DigiRig. Then wait a few seconds, so that Wine itself stops too. Open KOGGE Chat and choose COM50. RigReady then puts that number on the card too. Undo it with `wine reg delete 'HKLM\Software\Wine\Ports' /v COM50 /f`.
- **Another folder:** RigReady looks in `~/.wine`, or in the folder of `WINEPREFIX`. If you use another folder, look up the number yourself with `ls -l <folder>/dosdevices`.
- **Sound card:** in Wine you see the names from the sound settings of Linux. RigReady looks them up and puts them on the card.
  Choose that name, not the Windows default or *PulseAudio*: those follow the default of Linux, which may change when you plug in a DigiRig, for example.
  Do not choose the name that starts with *Monitor* either: that is the sound the computer itself sends to that card. Check the choice after plugging in or unplugging a sound card.
- **The sound card is not in the list:** then Linux does not offer it. Often another program for your transceiver holds it; RigReady names that program if it can see it. Otherwise its profile is off: open PulseAudio Volume Control (`pavucontrol`), tab *Configuration*, and choose a profile with output and input. Then open KOGGE Chat again.

Receiving and transmitting with KOGGE Chat in Wine works; this was tested with an IC-7300.

The file with the settings of KOGGE Chat may hold passwords. RigReady does not open that file; you enter everything yourself. The maker of KOGGE Chat tested it
with the IC-7300 and the IC-9700.

### SSTV with MMSSTV

Everything is in *Option*, *Setup MMSSTV*. On the tab *TX*, leave *Port* on NONE and click *Radio command*. First choose the brand in the list at
the bottom: MMSSTV then fills in the commands and changes *xx*. Only then enter the rest.

- **xx** (Icom) is the CI-V address. The card shows the factory setting, 94 for the IC-7300 and A2 for the IC-9700. *Scan addr.* does not search that
  far; leave it off.
- **Baud:** the list always ends at 19200, on every version of Windows. Type a higher speed, such as 115200, in the box yourself. MMSSTV remembers it
  and shows it from then on.
  Rather do not lower the speed of the transceiver: WSJT-X, JTDX, AX25Chat and other programs on that computer still use the old speed and will no
  longer find the transceiver. If you want to use 19200 anyway, set *MENU > SET > Connectors > CI-V > CI-V USB Baud Rate* of the IC-7300 to Auto. According
  to Icom the transceiver then follows the speed of the program. Check your other programs afterwards.
- **Which Baud Rate on the transceiver?** For the USB cable *CI-V USB Baud Rate* counts. *CI-V Baud Rate* is for the [REMOTE] jack and *CI-V DATA Baud
  Rate* (IC-9700) for the [DATA] jack. That the last one does not go above 19200 does not matter for USB.
- **DTR/RTS: PTT** is on for Icom. Otherwise MMSSTV keeps RTS on all the time, and the transceiver may start transmitting if its menu USB SEND is set
  to RTS. For Yaesu it is off, because the transceiver may need RTS to answer.
- **VFO polling** is NONE for the FT-991A. MMSSTV misreads the frequency of this transceiver and would show 1.423 MHz instead of 14.230, for example.

You set the mode on the transceiver yourself. MMSSTV does not change it.

### SSTV with YONIQ

Install OmniRig and fill that in first, on the tab *RIG 1*. Then tick *Omni-Rig* on the tab *TX* in YONIQ. The memories M1 to M9 ask for plain LSB,
USB or FM. Set your transceiver back to the data mode afterwards, or it may transmit the microphone.

This was tested with an IC-9700 and YONIQ 1.13.3. MMSSTV was tested with Icom too, not yet with Yaesu.

### SSTV with QSSTV (Linux)

Everything is in *Options*, *Configuration*, on the tabs *Sound* and *CAT*.

- **Audio Interface** is on PulseAudio by default. Then QSSTV always takes the standard sound card of the computer. So choose ALSA, and in both lists
  the line that starts with `hw:CARD=` and the name of the card. Other programs cannot use that card at the same time.
- **No line with `hw:CARD=`**, only one with `usbstream`? Then you probably have the Flatpak of QSSTV, with a list of its own. `usbstream` does not work with
  your transceiver. Install the normal package (`sudo apt install qsstv`) and remove the Flatpak; RigReady warns if it sees that one.
- **Enable PTT serial Interface** makes the transceiver transmit through RTS. That is for a DigiRig without CAT. **Enable Hamlib Cat Interface** is
  for a transceiver with CAT, such as the IC-7300. Turn on only one: if both are on with the same port, QSSTV turns the first one off.
- **PTT Control via** stays on CAT (Voice port), in the data mode too. QSSTV then sends the plain command to transmit, the same one as RigReady uses in
  *Test transmit*.
- **TX on Delay** is the time in seconds between keying the transmitter and the sound. With 0.3 the start of the picture is not lost.
- **Auto Slant** on the tab *Receive* is off by default. Turn it on: it straightens a picture if the sound cards of the sender and the receiver do
  not run at exactly the same speed. Without it you see a slanted edge and shifted colours.
- **The list of frequencies** in QSSTV changes the mode too. You choose which one on the tab *Frequencies*, at *Modulation*: take PKTLSB, PKTUSB or PKTFM. With
  ordinary LSB, USB or FM your transceiver may transmit the microphone. PKTFM sets an FT-818 to PKT.
- **Swap left and right channel** swaps left and right when transmitting. QSSTV only gives sound on the left. An FT-818 on an SCU-17 therefore transmitted a bare
  carrier, and with this box ticked it worked. So RigReady lists it for an FT-817, 818, 857 or 897 on an SCU-17. If another transceiver transmits without sound,
  try it there too.
- **Is the sound card in use?** Often PipeWire or PulseAudio, the sound of Linux itself, holds it. You can see that with `fuser -v /dev/snd/*`. Turn off the profile
  of the card in `pavucontrol`, tab *Configuration*, or with `pactl list short cards` and then `pactl set-card-profile <card> off`. Programs in Wine, such as
  KOGGE Chat, need the profile on again.
- **The CAT port** can get another number when you plug the cable in again, for example ttyUSB0 instead of ttyUSB1. Then enter the fixed name that RigReady
  gives below the card.

Tested with QSSTV 9.5.8: an FTM-200D on a DigiRig, and an FT-818 with CAT on an SCU-17.

### Packet with AX25Chat

AX25Chat has its own search, *Zoek mijn set*, which finds the same transceiver. The card shows what is filled in after that, so you can compare. If the
search fails, enter it yourself at *Set*, *Handmatig instellen*.

- **Menus of the FT-991 and FT-991A:** 074, 075, 077 and 079 are for 2 m and 70 cm. RigReady always shows them, even if your transceiver is on HF now. 062,
  070, 072 and 073 are for packet on HF.
- **079 FM PKT MODE** should be 1200. Only for 9600 baud do you set it to 9600.
- **Handshake** stays on *Standaard van het model* (default of the model), unless the card says otherwise.
- **Modem** on *Automatisch* follows the frequency. After *Zoek mijn set* it may also say 1200 or 300 baud, to suit your transceiver. That is fine too.
- **TXDELAY** is the time in milliseconds between keying the transmitter and the message. 300 is usually fine; the UV-5R needs 350.
- **Transceiver unknown to AX25Chat:** then the card shows only the sound, with a message.

The menus and the control were tested with AX25Chat on real transceivers. The card of RigReady was not yet.

### Yaesu FT-817 and FT-818

These transceivers have no USB of their own. RigReady was tested with an FT-818 on an SCU-17. The computer cannot read the menus, so check them yourself:

| Menu | FT8, and SSTV on HF | Packet, and SSTV in FM | As it leaves the factory |
|---|---|---|---|
| Mode on the transceiver | DIG | PKT | |
| 26 DIG MODE | USER-U (SSTV below 10 MHz: USER-L) | | RTTY |
| 25 DIG MIC | around 50 | | 50 |
| 24 DIG DISP | 0 Hz | | 0 Hz |
| 27 DIG SHIFT | 0 Hz | | 0 Hz |
| 40 PKT RATE | | 1200 | 1200 |
| 39 PKT MIC | | around 50 | 50 |

On these transceivers PKT is FM with the sound from the computer; in ordinary FM they transmit the microphone. So use PKT for SSTV on 144.500 MHz and for packet.

*Test control* warns if PKT RATE is on 9600. Only set PKT RATE to 9600 if you really work with 9600 baud: the sound then takes another way through the transceiver. The numbers of the FT-817 come from
the manual. The FT-857 has other numbers, see *Yaesu FT-857 and FT-897* below.

After you click *Test transmit* it takes a few seconds before the transceiver transmits. That is how long Hamlib waits with these transceivers when it opens the port.

### Yaesu FT-857 and FT-897

These transceivers have no USB of their own either. The numbers come from the manuals and were not checked on a real one yet. They are also right for the FT-857D and FT-897D.
The computer cannot read the menus, so check them yourself:

| Menu | FT8, and SSTV on HF | Packet, and SSTV in FM | As it leaves the factory |
|---|---|---|---|
| Mode on the transceiver | DIG | PKT | |
| 019 CAT RATE | 4800, 9600 or 38400: RigReady tries all three | the same | 4800 |
| 020 CAT/LIN/TUN | CAT | CAT | CAT |
| 036 DIG DISP | 0 Hz | | 0 Hz |
| 037 DIG GAIN | around 50 | | 50 |
| 038 DIG MODE | USER-U (SSTV below 10 MHz: USER-L) | | RTTY-L |
| 039 DIG SHIFT | 0 Hz | | 0 Hz |
| 040 DIG VOX | 0 | | 0 |
| 071 PKT 1200 | | around 50 | 50 |
| 073 PKT RATE | | 1200 | 1200 |

If you do not see a menu, first set 001 EXT MENU to ON.

### An FT-817, 818, 857 or 897 on a DigiRig or microHAM

With these interfaces, opening the wrong port can make the transceiver transmit. So RigReady does not search there by itself; you choose it in step 3. Connect an antenna or
dummy load. A real FT-897 behind a microHAM was found; transmitting through RTS and the DigiRig were only tried with a simulated transceiver.

- **DigiRig with a CAT cable:** choose *Yaesu FT-817, 818, 857, 897*. You need two cables: one for sound and transmitting, and one for CAT. The DigiRig must be set to *logic levels*.
- **Virtual port, as with the Router of microHAM (Windows):** under *Is your transceiver behind a virtual port?* RigReady shows the ports that another program made.
  Choose the port that is for CAT in the Router, not the one for PTT. The Router must stay open, also when you use your FT8 program afterwards.
  On such a port RigReady only looks for these four Yaesus.
- **Sound card:** a microHAM USB Interface III has its own sound card (*USB Audio CODEC* or *USB Audio Device*), a USB Interface II does not. RigReady suggests a separate USB sound card; if that is not the right one, choose another.
  RigReady cannot choose the sound card inside a Windows computer yet.
- **What makes your transceiver transmit?** RigReady asks this for a virtual port. Look in the Router of microHAM which port is after *PTT*. If there is a port with RTS,
  choose *RTS on* that port: RigReady only opens it for the transmit test, and your program gets PTT on RTS with that port. MMSSTV and YONIQ then only use that PTT port, without CAT.
  If there is no port at PTT, choose *A command via CAT*.
- **Name of the sound card:** on Windows RigReady shows the names from the sound settings. If you give a sound card your own name there, such as *FT-897*, you see it in RigReady.
- **In use:** first close flrig, CAT4OM, OmniRig and other programs that use the port, or leave flrig or CAT4OM open and choose that in step 2. Leave the Router of microHAM open.
- **RTS off:** on a DigiRig, CAT and transmitting use the same COM port, and RTS makes the transceiver transmit. So the card keeps RTS off, or on only while transmitting (MMSSTV). QSSTV, KOGGE Chat and
  AX25Chat have no setting for it; with those the transceiver may keep transmitting. RigReady then warns on the card.
- **AX25Chat** does not show virtual ports yet.

### Yaesu FT-710

A first FT-710 was found, and transmitted with JTDX on Windows. The menus and buttons have not been compared with a real one yet; what follows comes from the Yaesu manual, the source code of Hamlib and a guide by other amateurs.

- **Connecting:** on Windows, install the USB driver from Yaesu first. Use the square USB connector at the back; sound and control share that one cable. The flat
  connector is for a mouse or keyboard.
- **Port:** you see two. RigReady uses the *Enhanced COM Port* (CAT-1). Its speed is set by *CAT-1 RATE*, 38400 from the factory.
- **Menus:** press *FUNC* and choose *RADIO SETTING*, *MODE PSK/DATA*. MOD SOURCE should be USB or AUTO, RPTT SELECT should be OFF. With AUTO the sound comes from
  the computer when your program keys the transceiver, and from the microphone when you press that yourself.
- **WIDTH:** for DATA it is 600 Hz from the factory. Then you hear only a small part of the FT8 stations. Set it to 3000 Hz or wider.
- **PRESET:** this button with the modes is meant for FT8 and has its own settings. Touch and hold it and check them: RPTT SELECT is on RTS from the factory and
  should be OFF. Whether RigReady sees the settings of PRESET has not been tested yet.
- **PROC and MIC EQ:** RigReady does not read these on this transceiver. According to the manual, PROC only works in USB and LSB.
- **SSTV in FM on 10 and 6 metres:** the same menus under *MODE FM* matter for that. RigReady shows them if the transceiver is above 28 MHz.
- **Names in other programs:** whether MSHV, OmniRig and flrig call the FT-710 exactly that has not been checked yet.
- **AX25Chat** does not know the FT-710 yet.

### Yaesu FTDX101D and FTDX101MP

A first FTDX101MP was found, and transmitted with WSJT-X on Windows. The menus and buttons have not been compared with a real one yet; what follows comes from
the Yaesu manuals, the source code of Hamlib and guides by other amateurs. The D and the MP have the same menus; the MP transmits with 200 watts, the D with 100.

- **Connecting:** on Windows, install the USB driver from Yaesu first. Sound and control share one cable, on the USB connector for the computer at the back.
- **Port:** you see two. RigReady uses the *Enhanced COM Port*. Its speed is set by *CAT RATE*, 4800 from the factory; 38400 is quicker.
- **Menus:** press *FUNC* and choose *RADIO SETTING*, *MODE PSK/DATA*. DATA MOD SOURCE should be REAR, REAR SELECT should be USB and RPTT SELECT should be DAKY.
  Mind REAR SELECT in particular: it is DATA from the factory, and then the sound from the computer does not reach the transceiver.
- **DATA OUT SELECT:** the transceiver has two receivers. On MAIN the computer hears the main one, which is the one your program works with.
- **WIDTH and R.FIL:** for DATA, WIDTH is 500 Hz from the factory. Then you hear only a small part of the FT8 stations. Set it to 3000 Hz. The filter R.FIL
  comes before that: set it to 3 kHz or 12 kHz.
- **PRESET:** is meant for FT8, but according to other amateurs it puts the transceiver in USB instead of DATA-U. RigReady assumes DATA-U: then do not use PRESET.
- **PROC and MIC EQ:** RigReady does not read these on this transceiver. According to the manual, PROC only works in USB and LSB.
- **Power:** FT8 transmits at full power for long periods. Turn the power down, especially on the MP.
- **SSTV in FM on 10 and 6 metres:** the same menus under *MODE FM* matter for that. RigReady shows them if the transceiver is above 28 MHz.
- **Names in other programs:** flrig calls it *FTdx101D* or *FTdx101MP*. Whether MSHV and OmniRig call it exactly that has not been checked yet.
- **AX25Chat** does not know the FTDX101 yet.

### Icom IC-7300MK2

To RigReady this is another transceiver than the IC-7300: it has another CI-V address and other menu numbers. New, and not tested with a real one yet; what
follows comes from the CI-V guide of Icom and the source code of Hamlib.

- **Connecting:** with one USB cable. Windows shows two COM ports (A and B) and a sound card called *USB Audio Device*. Control is on port A.
- **CI-V address:** B6 from the factory. If you changed it to 94 (the address of the IC-7300), set it back to B6; otherwise RigReady does not find it.
- **Data mode:** set it to *USB-D*.
- **Menus:** they are under *MENU > SET > Connectors*. *DATA MOD* should be USB and *USB SEND* should be OFF.
- **Your program:** choose *Icom IC-7300MK2*, not *IC-7300*. If it is not in the list, your program is too old: Hamlib knows it from version 4.7.
- **AX25Chat** does not know this transceiver yet.

### Icom IC-7610

A first IC-7610 was found, transmitted via CAT on Windows, and the menus and buttons that RigReady reads were compared with its screen. The rest of what follows comes from
the manual and the CI-V guide of Icom.

- **Connecting:** on Windows, install the USB driver from Icom first. Use the connector *USB 1* at the back; sound and control share that one cable.
- **Data mode:** the transceiver has three: D1, D2 and D3. Set it to *USB-D1*. RigReady only checks the setting for D1.
- **Menus:** they are under *MENU > SET > Connectors*. Mind *DATA1 MOD* in particular: it is ACC from the factory, and then the sound from the computer does not
  reach the transceiver. Set it to USB. *USB SEND* should be OFF and *CI-V USB Port* should be Unlink from [REMOTE].
- **CI-V address:** 98 from the factory.
- **SSTV in FM on 10 and 6 metres:** DATA1 MOD matters for that too. RigReady does not read the buttons for FM on this transceiver.
- **Names in other programs:** whether MSHV, OmniRig and flrig call it exactly that has not been checked yet.

### Xiegu G90

New, and not tested with a real G90 yet; what follows comes from the manual of the transceiver and the source code of Hamlib. The G90 has no USB of its own. So
you need cables or an interface for control (CAT) and sound:

- **DE-19 by Xiegu:** sound and control through one USB cable. RigReady finds both.
- **The blue USB cable of the transceiver, with a separate USB sound card:** the cable only does control. RigReady cannot see which sound card belongs to the
  transceiver. If there is one loose card, RigReady takes it (*probably of this rig*); if there are more, you choose.
- **The blue USB cable, with the sound on the jacks of the computer itself:** on Linux you can choose that sound card (*Inside the computer*). If your transceiver is
  not connected to it, the receive test may hear the microphone of your laptop; then choose the right one. On Windows, RigReady does not know the sound card inside the
  computer: there you can test control, but not receiving and transmitting.
- **DigiRig:** choose *Xiegu G90* yourself in step 3. RigReady does not search there on its own, because opening the port may make a DigiRig key the transceiver very briefly.

The control cable goes into the jack on the side of the control head. **Plug the blue cable into the transceiver only when it is on, and unplug it before you
switch the transceiver on again.** Otherwise it may think that new firmware is coming and no longer start normally. This does not happen with a DE-19.

- **Menus:** the computer cannot read them. RigReady lists what matters; check it on the transceiver yourself.
- **U-D:** put the transceiver in U-D (or L-D) yourself. RigReady can see that from firmware 1.80. With older firmware the test says USB, and then RigReady does not transmit.
  The version is in the system menu, item 10.
- **Mode on None:** in WSJT-X and related programs, *Mode* is *None* for the G90. Older versions of Hamlib cannot choose U-D.
- **Force Control Lines on Low:** only with a DigiRig. With RTS high the transceiver would keep transmitting.
- **flrig** knows the G90 twice. RigReady names *Xiegu-G90*. Choose *Xiegu-G90v4* if you also want to see U-D and L-D in flrig; that has not been tested yet.
- **AX25Chat** does not know the G90 yet.

### A transceiver without CAT on a DigiRig

Some transceivers do not answer the computer. The DigiRig only makes them transmit and passes on the sound. RigReady then finds the DigiRig, but not
the transceiver. If you choose packet or SSTV, you tell RigReady which transceiver it is, in the step where it searches. You can also do that if a transceiver
with CAT was found as well.

- **Yaesu FTM-200D:** RigReady lists the menus that matter. Check them on the transceiver yourself. This was tested with a DigiRig for packet and
  SSTV.
- **Baofeng UV-5R:** only for packet. Here too RigReady lists the menus that matter, tested with a DigiRig and AX25Chat.
- **Other FM transceiver:** RigReady does not know its menus. Set it to ordinary FM, turn off power saving and scanning, and adjust the volume yourself.
- **Testing:** RigReady cannot read the frequency. So check yourself that your transceiver is on a free amateur frequency; you confirm that with the
  tick. Listen on another receiver and check that the transceiver stops after 2 seconds.
- **MMSSTV and YONIQ (Windows):** on the tab *TX*, choose the port of the DigiRig at *Port*. You do not use *Radio command* and *Omni-Rig*.

### A handheld on an AIOC

The [AIOC](https://github.com/skuep/AIOC) (All-In-One-Cable) is a USB cable with a sound card and PTT for handhelds such as the Quansheng UV-K5 and the
Baofeng UV-5R. RigReady supports it since 0.31 for packet with AX25Chat. This has not been tested with a real AIOC yet.

- **Transmitting:** the AIOC keys while DTR on its port is on and RTS is off. A program that only switches RTS, or turns on DTR and RTS together, does not make it
  transmit. This is so from firmware 1.2.0 of the AIOC on. If you changed that setting in the AIOC itself, change it back.
- **SSTV:** not possible through RigReady yet. MMSSTV turns on DTR and RTS together, so the AIOC does not key. QSSTV cannot turn RTS off separately without the transceiver staying on transmit.
- **Quansheng UV-K5:** RigReady lists the menus that matter, with the names of the firmware by egzumer. Other firmware may have other names.
- **The transceiver keeps transmitting, or the USB connection drops:** your own signal gets onto the USB cable. Use low power, a separate antenna at a distance
  and ferrite on the cable.

### MMSSTV through Ham Radio Deluxe

This needs the plug-in [HRDPTT](https://github.com/ja7ude/HRDPTT_vs2026), version 0.60 or newer. Older versions can make HRD 6.10 crash as soon as you
transmit. Put `HRDPTT.mmr` in the folder of MMSSTV and choose the *Port* HRDPTT in *Radio command*. Its author tested it with MMTTY.

### Through flrig or CAT4OM that already works

If flrig or CAT4OM already controls your transceiver, choose *Through flrig, which already works* or *Through CAT4OM, which already works* in step 2. **That program then
stays open.** RigReady asks it for the frequency and the mode, and uses it to test transmitting. This works with WSJT-X, JTDX, WS, WSJT-Z, MSHV, JS8Call and Fldigi.

- **flrig:** make sure that flrig shows the frequency of your transceiver. You set up transmitting in flrig itself, in *Config > Setup > Transceiver > PTT-Generic*: through CAT, or
  with RTS on a separate port, as with a microHAM.
- **CAT4OM:** turn on *Hamlib Rigctl emulation*, for your radio and also for the group it is in. Give each radio its own group. The port is set in the group; enter the
  same port in step 2 of RigReady. RigReady starts with 4532. Then restart CAT4OM and your FT8 program. In CAT4OM one program controls; the others only read.
  So before *Test transmit*, close the program that already controls.
- **Which transceiver:** flrig tells it. CAT4OM does not; choose it from the list there.
- **Sound card:** choose it yourself if you have more than one. If a card has the name of your transceiver in Windows, such as *FT-897*, RigReady suggests that one.
- **Menus:** RigReady cannot read them this way. You see which settings are needed and check them yourself.
- **Test transmit:** look at the transceiver to see that it really transmits and stops. flrig and CAT4OM also report success when the transceiver no longer answers.
- **Another port:** in step 2, under *Port of that program*. flrig normally uses 12345.
- Another program that works like `rigctld` of Hamlib: choose CAT4OM for it too.
- Sharing what worked is not possible this way: RigReady does not know how the transceiver itself is connected.

Tried with the real flrig and with `rigctld`, both with a simulated FT-897. CAT4OM itself and a real transceiver not yet.

### Through Ham Radio Deluxe

The top of the card tells how to connect HRD to your transceiver. Then click *Check HRD*. RigReady asks HRD which transceiver, frequency and
mode it sees, and whether the *TX* button is there. It only asks: RigReady never transmits or changes anything through HRD.

- **Mode on None:** your FT8 program looks for the data mode in HRD, but does not know every name. With an unknown name it chooses plain USB,
  and then your transceiver may transmit the microphone. That is why it says *None* until RigReady has seen that the program knows the name.
  Set your transceiver to DATA-USB or USB-D yourself.
- **Transmitting** you test in your FT8 program, with *Test PTT*. Use a dummy load and check that the transceiver stops again.
- **HRD does not let RigReady in:** other programs come in through port 7809. Check that HRD Rig Control is open and connected.

These details have not been tested with a real transceiver yet.

### Useful alongside

For FT8 and FT4, programs that go well with it are listed below the card, with a download link, or *found* if you already have them. This part is not printed.

- **GridTracker2** shows the stations on a map, **Log4OM** is a logbook. How to run them next to your FT8 program is explained below.

### Using GridTracker2 or Log4OM as well

These programs get in each other's way in two places:

- **The port of your transceiver.** Only your FT8 program opens it. GridTracker2 opens the port only if you use its *Rig Control* with
  *Connect*; Log4OM does if CAT is on there. Leave that off. Sharing works through flrig or CAT4OM, see above; OmniRig will come to RigReady later.
- **The messages of your FT8 program** (UDP, port 2237). Normally only one program can receive them. If you use one, that one receives
  them. If you use both, GridTracker2 receives them and passes logged contacts on to Log4OM through port 2236.

The bottom of the card shows what to enter in each program. If one of the two is open when RigReady looks, that part is already unfolded.
Only what is unfolded is printed. These settings have not been tested yet.

## Updating

Shortly after starting and then every day, RigReady looks on GitHub for a new version. Nothing about you or your transceiver is sent.
If there is one, a window offers *Update* and *Later*. After *Later* a bar stays at the top. You can also check yourself under *About*.
Without internet nothing happens.

- **Windows:** RigReady downloads the installer, closes and starts it.
- **Linux:** RigReady downloads the `.deb` and Linux asks for your password. If that fails, you see the command to do it yourself.
- **Message about a certificate:** the connection to GitHub could not be checked safely. Check the date of the computer. A virus scanner that checks
  secure connections can cause this too. In that case get the new version with your browser from
  [the releases page](https://github.com/ieddev/rigready/releases). Since 0.36 RigReady skips expired certificates that are still in Windows.

## Question or problem

Your message is mailed to the makers through ied.nl. Enter your e-mail address if you want an answer. *See what is sent along* shows
exactly what is included: USB ports, transceiver found, menu settings and test results. Untick the box if you do not want that. If sending
fails you can save the message as a file.

## Good to know

- RigReady works only on your own computer. Other computers in your network cannot reach it.
- Settings (language, e-mail address, which transceiver you shared) are in `%APPDATA%\RigReady` (Windows) or `~/.local/share/rigready` (Linux).
- On Linux the package gives whoever sits at the computer access to USB serial devices. You need not join the group `dialout`.
- RigReady is free of charge and stays that way. If you would still like to contribute, **About** has the link *Donate with PayPal*. It opens in
  your browser; you pay at PayPal itself, to *Innovative Electronics & Datasystems* (Gert, PD3PAM). RigReady does not see whether you give anything and never asks for it.
