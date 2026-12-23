# 3DNetbox — Phase 1 Catalog Coverage Ledger

**Generated:** `2026-12-22T21:25:26Z`

> **Completeness Disclaimer (Non-Negotiable #3):** This catalog is **not** claimed to be exhaustive across all hardware ever manufactured. All counts below reflect measured coverage against named, verifiable sources, with explicit known gaps listed per vendor.

## Aggregate Summary

| Metric | Measured Count |
|---|---:|
| Vendors cataloged | **54** |
| Hardware devices | **5,150** |
| Hardware modules (line cards, PSUs, cassettes, NICs, etc.) | **1,877** |
| Rack types | **114** |
| Module bay types | **144** |
| Standards / passive / cable / transceiver / facility entries | **208** |
| Devices with verified mm dimensions (HxWxD) | **296** |
| Racks with verified/partial mm dimensions | **114** |
| Devices with upstream image ref (marked `redistributable: unknown` / NOT shipped) | **1,505** |
| 3D Tier assignment (T0 / T1 / T2 / T3) | `6,825` / `26` / `281` / `9` |

## Per-Vendor Coverage Table

| Vendor | Devices | Modules | Racks | Dims Verified (Dev / Rack) | Upstream Img Refs (Non-Redist.) | Tiers (T0/T1/T2/T3) | Sources Checked |
|---|---:|---:|---:|---:|---:|---|---:|
| **A10** (`a10`) | 7 | 0 | 0 | 6 / 0 | 0 | `1/0/6/0` | 3 |
| **Allied Telesis** (`allied-telesis`) | 79 | 36 | 0 | 0 / 0 | 0 | `115/0/0/0` | 1 |
| **APC / Schneider Electric** (`apc-schneider`) | 173 | 7 | 9 | 7 / 9 | 38 | `177/0/11/1` | 13 |
| **Arista** (`arista`) | 294 | 90 | 0 | 6 / 0 | 186 | `378/0/6/0` | 6 |
| **Avocent** (`avocent`) | 40 | 0 | 0 | 0 / 0 | 0 | `40/0/0/0` | 1 |
| **Belden** (`belden`) | 3 | 1 | 0 | 0 / 0 | 2 | `4/0/0/0` | 1 |
| **Broadcom** (`broadcom`) | 0 | 24 | 0 | 0 / 0 | 0 | `24/0/0/0` | 1 |
| **Brocade** (`brocade`) | 33 | 6 | 0 | 9 / 0 | 0 | `30/0/9/0` | 9 |
| **Check Point** (`check-point`) | 57 | 13 | 0 | 7 / 0 | 3 | `63/0/7/0` | 8 |
| **Ciena** (`ciena`) | 73 | 34 | 0 | 0 / 0 | 58 | `107/0/0/0` | 1 |
| **Cisco** (`cisco`) | 1150 | 561 | 0 | 26 / 0 | 452 | `1683/6/19/3` | 5 |
| **CommScope** (`commscope`) | 18 | 8 | 0 | 0 / 0 | 7 | `26/0/0/0` | 1 |
| **Corning** (`corning`) | 6 | 7 | 0 | 3 / 0 | 0 | `8/0/2/3` | 7 |
| **CyberPower** (`cyberpower`) | 17 | 2 | 1 | 0 / 1 | 0 | `20/0/0/0` | 1 |
| **Dell** (`dell`) | 180 | 103 | 0 | 28 / 0 | 45 | `254/6/22/1` | 3 |
| **Eaton** (`eaton`) | 76 | 4 | 2 | 0 / 2 | 22 | `82/0/0/0` | 1 |
| **Edgecore** (`edgecore`) | 19 | 11 | 0 | 0 / 0 | 6 | `30/0/0/0` | 1 |
| **Extreme Networks** (`extreme-networks`) | 231 | 86 | 0 | 6 / 0 | 42 | `311/0/6/0` | 7 |
| **F5** (`f5`) | 23 | 4 | 0 | 7 / 0 | 15 | `20/0/7/0` | 5 |
| **Fortinet** (`fortinet`) | 193 | 8 | 0 | 32 / 0 | 62 | `169/2/30/0` | 5 |
| **FS** (`fs`) | 51 | 75 | 0 | 0 / 0 | 6 | `126/0/0/0` | 1 |
| **Generic** (`generic`) | 68 | 2 | 0 | 0 / 0 | 18 | `70/0/0/0` | 1 |
| **H3C** (`h3c`) | 13 | 0 | 0 | 13 / 0 | 0 | `0/0/13/0` | 9 |
| **Hitachi Vantara** (`hitachi`) | 8 | 0 | 0 | 5 / 0 | 0 | `3/0/5/0` | 4 |
| **HPE** (`hpe`) | 589 | 206 | 8 | 29 / 8 | 193 | `774/7/21/1` | 4 |
| **Huawei** (`huawei`) | 107 | 56 | 0 | 4 / 0 | 29 | `158/0/5/0` | 6 |
| **Inspur** (`inspur`) | 6 | 0 | 0 | 5 / 0 | 0 | `1/0/5/0` | 6 |
| **Intel** (`intel`) | 10 | 32 | 0 | 0 / 0 | 0 | `42/0/0/0` | 1 |
| **Juniper** (`juniper`) | 300 | 136 | 0 | 7 / 0 | 62 | `429/0/7/0` | 8 |
| **Lantronix** (`lantronix`) | 84 | 8 | 0 | 0 / 0 | 2 | `92/0/0/0` | 1 |
| **Legrand / Chatsworth / Conteg** (`legrand-chatsworth-conteg`) | 3 | 0 | 36 | 0 / 36 | 1 | `39/0/0/0` | 1 |
| **Lenovo / IBM** (`lenovo-ibm`) | 52 | 76 | 1 | 5 / 1 | 15 | `124/0/5/0` | 6 |
| **Leviton** (`leviton`) | 10 | 5 | 0 | 0 / 0 | 3 | `15/0/0/0` | 1 |
| **MikroTik** (`mikrotik`) | 120 | 8 | 0 | 25 / 0 | 27 | `103/0/25/0` | 3 |
| **NetApp** (`netapp`) | 33 | 8 | 0 | 6 / 0 | 8 | `34/0/7/0` | 8 |
| **Nokia** (`nokia`) | 68 | 89 | 0 | 4 / 0 | 20 | `153/0/4/0` | 5 |
| **NVIDIA / Mellanox** (`nvidia-mellanox`) | 33 | 11 | 0 | 7 / 0 | 2 | `37/0/7/0` | 8 |
| **Opengear** (`opengear`) | 69 | 0 | 0 | 6 / 0 | 4 | `63/0/6/0` | 6 |
| **Palo Alto Networks** (`palo-alto-networks`) | 84 | 8 | 0 | 7 / 0 | 34 | `85/0/7/0` | 7 |
| **Panduit** (`panduit`) | 61 | 44 | 38 | 6 / 38 | 23 | `135/1/7/0` | 8 |
| **Pure Storage** (`pure-storage`) | 8 | 0 | 0 | 2 / 0 | 0 | `0/0/8/0` | 6 |
| **QNAP** (`qnap`) | 56 | 10 | 0 | 0 / 0 | 15 | `66/0/0/0` | 1 |
| **Raritan** (`raritan`) | 28 | 0 | 0 | 0 / 0 | 0 | `28/0/0/0` | 1 |
| **Rittal** (`rittal`) | 8 | 0 | 17 | 0 / 17 | 5 | `25/0/0/0` | 1 |
| **Server Technology** (`server-technology`) | 7 | 0 | 0 | 0 / 0 | 0 | `7/0/0/0` | 1 |
| **Siemon** (`siemon`) | 14 | 0 | 0 | 0 / 0 | 0 | `14/0/0/0` | 1 |
| **Smartoptics** (`smartoptics`) | 7 | 21 | 0 | 0 / 0 | 1 | `28/0/0/0` | 1 |
| **SonicWall** (`sonicwall`) | 37 | 11 | 0 | 0 / 0 | 0 | `48/0/0/0` | 1 |
| **Sophos** (`sophos`) | 24 | 5 | 0 | 0 / 0 | 6 | `29/0/0/0` | 1 |
| **Supermicro** (`supermicro`) | 125 | 48 | 0 | 23 / 0 | 29 | `150/4/19/0` | 3 |
| **Synology** (`synology`) | 69 | 10 | 0 | 0 / 0 | 11 | `79/0/0/0` | 1 |
| **Ubiquiti** (`ubiquiti`) | 243 | 3 | 0 | 5 / 0 | 51 | `241/0/5/0` | 6 |
| **Vertiv** (`vertiv`) | 21 | 0 | 2 | 0 / 2 | 0 | `23/0/0/0` | 1 |
| **WTI** (`wti`) | 62 | 0 | 0 | 0 / 0 | 2 | `62/0/0/0` | 1 |

## Standards, Passive, Cables, Transceivers, Power & Facility Catalogs

| Domain | File | Entries | Categories |
|---|---|---:|---|
| `cables_and_transceivers` | `catalog/standards/cables_and_transceivers.json` | 114 | copper_cable (18), direct_attach_and_aoc (27), fiber_optic (31), power_cord_and_connector (20), transceiver (18) |
| `patch_panels_and_odf` | `catalog/standards/patch_panels_and_odf.json` | 43 | copper_patch_panel (18), fiber_patch_panel (6), mpo_mtp_cassette (4), odf_and_ocdf (6), splice_and_telecom_frames (9) |
| `power_and_facility` | `catalog/standards/power_and_facility.json` | 30 | cooling (7), facility (11), power (12) |
| `racks_and_accessories` | `catalog/standards/racks_and_accessories.json` | 21 | rack (14), rack_accessory (7) |

## Per-Vendor Top Families, Sources & Known Gaps

### A10 (`a10`)
- **Top families:** Thunder ADC (5, 5 mm-verified), Thunder (2, 1 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; A10 Networks Thunder Series Hardware Installation Portal [ok]; A10 Networks End-of-Sales Notice Hub [ok]
- **Gap:** Only 2 models in devicetype-library; AX and Thunder ADC/CGN/CFW families require official datasheet expansion.
- **Gap:** Current-generation Thunder 1060S/3060S/5460S/5860S/7655S/14045 and legacy AX Series models remain to be added from current A10 datasheets.

### Allied Telesis (`allied-telesis`)
- **Top families:** X53 (14, 0 mm-verified), X51 (9, 0 mm-verified), X23 (8, 0 mm-verified), GS98 (6, 0 mm-verified), X93 (5, 0 mm-verified), IE20 (4, 0 mm-verified), IE34 (4, 0 mm-verified), X33 (4, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** mm dimensions require vendor datasheet verification.

### APC / Schneider Electric (`apc-schneider`)
- **Top families:** AP44 (20, 0 mm-verified), AP79 (14, 0 mm-verified), AP95 (12, 0 mm-verified), AP78 (10, 0 mm-verified), Smart-UPS SRT (10, 1 mm-verified), AP88 (7, 0 mm-verified), AP89 (6, 0 mm-verified), SMT22 (5, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Schneider Electric / APC NetShelter SX 42U 600x1070 mm (AR3100) [ok]; Schneider Electric / APC NetShelter SX 42U 750x1070 mm (AR3150) [ok]; Schneider Electric / APC NetShelter SX 42U 600x1200 mm (AR3300) [ok]; Schneider Electric / APC NetShelter SX 42U 750x1200 mm (AR3350) [ok]; Schneider Electric / APC NetShelter SX 48U 600x1070 mm (AR3107) [ok]; Schneider Electric / APC Rack PDU 2G Metered 0U (AP8858) [ok]; Schneider Electric / APC Rack PDU 2G Switched 0U 32A 230V (AP8953) [ok]; Schneider Electric / APC Rack PDU 2G Switched 0U 16A/20A (AP8959) [ok]; Schneider Electric / APC NetShelter Rack ATS 1U 10A 230V (AP4421A) [ok]; Schneider Electric / APC Smart-UPS 1500VA RM 2U Datasheet (SMT1500RM2U) [ok]; Schneider Electric / APC Smart-UPS 3000VA RM 2U (SMT3000RM2U) [ok]; Schneider Electric / APC Smart-UPS On-Line 5000VA RM 3U Datasheet (SRT5KRMXLT) [ok]
- **Gap:** download.schneider-electric.com PDFs return 403 to bare curl; se.com product pages accessible.

### Arista (`arista`)
- **Top families:** DCS-70 (103, 3 mm-verified), DCS-72 (96, 2 mm-verified), DCS-71 (44, 0 mm-verified), CCS-72 (23, 1 mm-verified), DCS-73 (7, 0 mm-verified), DCS-75 (5, 0 mm-verified), CCS-71 (3, 0 mm-verified), CCS-75 (3, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Arista 7050X3 Series Datasheet [ok]; Arista 7280R3 1RU Gen3 QSG [ok]; Arista 7280R3 Series Overview [ok]; Arista 7060X5 Series Datasheet [ok]; Arista CCS-720XP Series Datasheet [ok]
- **Gap:** Older 7124/7150/7500E EOL chassis and newer 7800R4/7060X6 variants partially missing.

### Avocent (`avocent`)
- **Top families:** ACS (12, 0 mm-verified), PM10 (9, 0 mm-verified), PM20 (6, 0 mm-verified), PM30 (2, 0 mm-verified), ACS16 (1, 0 mm-verified), ACS48 (1, 0 mm-verified), ACS60 (1, 0 mm-verified), Cyclades (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** KVM drawers and ACS console servers require mm dimension verification.

### Belden (`belden`)
- **Top families:** RV6 (2, 0 mm-verified), AX10 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** FX UHD/ECX fiber enclosures and racks require expansion.

### Broadcom (`broadcom`)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** HBA/NIC module-types only in devicetype-library.

### Brocade (`brocade`)
- **Top families:** ICX (20, 0 mm-verified), Brocade Gen 6 FC (3, 3 mm-verified), Brocade Gen 7 FC (2, 2 mm-verified), Brocade X6 Director (2, 2 mm-verified), Brocade X7 Director (2, 2 mm-verified), FastIron (2, 0 mm-verified), 300 (1, 0 mm-verified), SAN (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Broadcom Brocade G610 Hardware TechDocs [ok]; Broadcom Brocade G620 Hardware Installation Guide [ok]; Broadcom Brocade G630 Hardware Installation Guide [ok]; Broadcom Brocade G720 Hardware Installation Guide [ok]; Broadcom Brocade G730 Hardware Installation Guide [ok]; Broadcom Brocade X6-4 Director Installation Guide [ok]; Broadcom Brocade X6-8 Director TechDocs [ok]; Broadcom Brocade X7 Director Specifications [ok]
- **Gap:** Fibre Channel SAN switches & directors (G610/G620/G720/X6/X7/DCX) heavily under-represented in devicetype-library.
- **Gap:** Legacy Brocade 5100/5300/6510/6520, DCX/DCX 8510 directors, and Brocade G710/G730X/7850 extension switches remain to be cataloged.

### Check Point (`check-point`)
- **Top families:** SG15 (9, 0 mm-verified), SG25 (5, 0 mm-verified), SG39 (4, 0 mm-verified), SG14 (3, 0 mm-verified), SG16 (3, 1 mm-verified), SG19 (2, 0 mm-verified), SG29 (2, 0 mm-verified), CPAC-15 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Check Point 6200 Security Gateway Datasheet [ok]; Check Point 6600 Security Gateway Datasheet [ok]; Check Point 7000 Security Gateway Datasheet [ok]; Check Point Quantum Force 9100 Datasheet [ok]; Check Point Quantum Force 9400 Datasheet [ok]; Check Point 16200 Security Gateway Datasheet [ok]; Check Point Quantum LightSpeed QLS250 Datasheet [ok]
- **Gap:** Legacy 4000/12000/21000 and newest Quantum Force generations partially missing.

### Ciena (`ciena`)
- **Top families:** 3926 (2, 0 mm-verified), 3928 (2, 0 mm-verified), 3948 (2, 0 mm-verified), 3984 (2, 0 mm-verified), 5130 (2, 0 mm-verified), 5132 (2, 0 mm-verified), 5134 (2, 0 mm-verified), 5144 (2, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** mm dimensions require Ciena hardware manual verification.

### Cisco (`cisco`)
- **Top families:** Meraki (126, 1 mm-verified), ISR (47, 0 mm-verified), Aironet (38, 0 mm-verified), C93 (17, 0 mm-verified), ASA55 (16, 1 mm-verified), SG25 (14, 0 mm-verified), SG35 (14, 0 mm-verified), N54 (13, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Cisco Catalyst 9400 Series Data Sheet [blocked_waf]; Cisco Catalyst 9200/9300/9500/9600/2960-X/3850/6500-E Data Sheets & HIGs [blocked_waf]; Cisco Nexus 9000 & MDS 9148T Hardware Installation Guides [blocked_waf]; Cisco ASR/ISR/NCS/7600 & Secure Firewall / ASA / UCS / WLC / Meraki Datasheets [partial]
- **Gap:** Legacy Catalyst 2960/3560/3750/4500/6500, 7600, CRS, older ASA/ISR/MDS, and newer UCS X-Series / Catalyst 9000X SKUs only partially covered in devicetype-library; www.cisco.com blocks bare automated HTTP fetches via Akamai WAF.
- **Gap:** Legacy CRS-1/CRS-3/CRS-X carrier routing chassis, full Catalyst 4500/6500/7600 line-card matrices, and newer Catalyst 9350/Nexus 9800 SKUs still require per-card mm dimension verification in subsequent batches.
- **Gap:** www.cisco.com enforces Akamai WAF blocking automated crawlers (HTTP 403 to bare curl).

### CommScope (`commscope`)
- **Top families:** HTK-19 (2, 0 mm-verified), 360-E-MOD-1U-24 (1, 0 mm-verified), 360-IPR-1100-E-GS6-1U-24 (1, 0 mm-verified), 360-iP-1100-E-GS6-1U-24 (1, 0 mm-verified), 360-imV-CNTRLR (1, 0 mm-verified), 360G2-1U-MOD-FX (1, 0 mm-verified), 360G2-1U-MOD-SD (1, 0 mm-verified), CPP-SDDM-SL-1U-24 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** FACT/NG4/Propel ODF racks and panels require datasheet expansion.

### Corning (`corning`)
- **Top families:** EDGE (3, 3 mm-verified), CCH-01 (1, 0 mm-verified), EDGE-01 (1, 0 mm-verified), MAXCSV-02 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Corning Optical Communications eCatalog — EDGE-01U 1U Housing [ok]; Corning Optical Communications eCatalog — EDGE-02U 2U Housing [ok]; Corning Optical Communications eCatalog — EDGE-04U 4U Housing [ok]; Corning EDGE Solutions Family Specification (LAN-2267-AEN) [ok]; Corning eCatalog — EDGE Module ECM-UM12-05-93Q (OM4 12F LC Duplex to MTP) [ok]; Corning eCatalog — EDGE Module ECM-UM12-04-89G (OS2 12F LC Duplex to MTP) [ok]
- **Gap:** Centrix ODF frames and CCH/EDGE8 cassette variants partially covered.

### CyberPower (`cyberpower`)
- **Top families:** CP15 (2, 0 mm-verified), CPS12 (2, 0 mm-verified), PDU20 (2, 0 mm-verified), BR10 (1, 0 mm-verified), CPS-12 (1, 0 mm-verified), OR10 (1, 0 mm-verified), OR15 (1, 0 mm-verified), OR22 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** mm dimensions require datasheet verification.

### Dell (`dell`)
- **Top families:** PowerEdge R (14, 14 mm-verified), PowerConnect (12, 0 mm-verified), OptiPlex (7, 0 mm-verified), VxRail (4, 0 mm-verified), PowerScale (3, 0 mm-verified), PowerEdge MX (2, 2 mm-verified), PowerSwitch S3048-ON (2, 0 mm-verified), Powerscale (2, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Dell Technologies Product Documentation & Support Manuals (www.dell.com/support/manuals) [blocked_waf]; Dell Technologies Spec Sheets & Technical Guidebooks CDN (i.dell.com) [ok]
- **Gap:** Legacy PowerEdge 9G-13G, Force10, EqualLogic, Compellent, PowerVault, Unity, and PowerStore generations under-represented in devicetype-library; www.dell.com enforces Akamai WAF blocking automated crawlers.
- **Gap:** Dell does not publish a centralized public model-wide EOSL table for PowerEdge servers; support lifecycle is tracked per unit Service Tag (EOSL dates for R710/R720/R730 and EqualLogic PS6100 are only publicly summarized by third-party trackers).
- **Gap:** PowerEdge tower servers (T550/T560/T640), PowerEdge C-series (C6520/C6620), PowerMax, PowerScale expansion nodes, and older Force10 Z-series/C-series modular switches require follow-up official datasheet enrichment.
- **Gap:** Additional devices added from official Dell documentation carry empty components ({}) until detailed per-port NetBox component extraction is completed in Phase 1/2.
- **Gap:** Dell Force10 S4810 exact weight varies by PSU/fan SKU and is left UNVERIFIED pending installation manual lookup.

### Eaton (`eaton`)
- **Top families:** Tripp (27, 0 mm-verified), Tripp-Lite (22, 0 mm-verified), 5PX1500iRT (1, 0 mm-verified), 5PX2200IRT (1, 0 mm-verified), 5PX3000IRT2U (1, 0 mm-verified), 5PX3000RTN (1, 0 mm-verified), 5SX1750RAU (1, 0 mm-verified), 9PX (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** Additional ePDU G3/G4, 9PX/93PM UPS, and rack enclosures require datasheet expansion.

### Edgecore (`edgecore`)
- **Top families:** AS73 (4, 0 mm-verified), AS46 (2, 0 mm-verified), ECS45 (2, 0 mm-verified), ES35 (2, 0 mm-verified), 5812-54X-O-AC-B (1, 0 mm-verified), 5912-54X-O-AC-F (1, 0 mm-verified), 5912-54XM-O-AC-F (1, 0 mm-verified), 7726-32X-O (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** Additional OCP/SONiC whitebox switches require datasheet expansion.

### Extreme Networks (`extreme-networks`)
- **Top families:** X44 (28, 0 mm-verified), X45 (20, 0 mm-verified), X46 (19, 0 mm-verified), FABRICENGINE-54 (15, 0 mm-verified), FABRICENGINE-55 (11, 1 mm-verified), FABRICENGINE-53 (9, 0 mm-verified), X25 (8, 0 mm-verified), FABRICENGINE-42 (7, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Extreme Networks 5520 Series Installation Guide [ok]; Extreme Networks 5720 Series Technical Specifications [ok]; Extreme Networks SLX 9150 Hardware Specifications [ok]; Extreme Networks SLX 9250 Hardware Specifications [ok]; Extreme Networks VSP 7400 Hardware Documentation [ok]; Extreme Networks X695 Hardware Specifications [ok]
- **Gap:** Legacy Summit/BlackDiamond/Avaya ERS models partially missing.

### F5 (`f5`)
- **Top families:** BIG-IP rSeries (6, 2 mm-verified), BIG-IP 2000 (1, 0 mm-verified), BIG-IP 3900 (1, 0 mm-verified), BIG-IP 4000s (1, 0 mm-verified), BIG-IP 4200v (1, 0 mm-verified), BIG-IP 5200v (1, 0 mm-verified), BIG-IP 5250v (1, 0 mm-verified), BIG-IP VPR-C2400 (1, 1 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; F5 BIG-IP i5000/i7000/i10000/i11000 Platform Guide [ok]; F5 BIG-IP iSeries Hardware Datasheet [ok]; F5 BIG-IP r5000/r10000 Series Platform Guide [ok]; F5 VIPRION 2400 Platform Guide [ok]
- **Gap:** Legacy BIG-IP 1600/3600/6900/8900/VIPRION blades and newest VELOS/rSeries partially missing.

### Fortinet (`fortinet`)
- **Top families:** FortiAP (21, 0 mm-verified), FortiAnalyzer (6, 5 mm-verified), FortiWeb (5, 0 mm-verified), FortiGate Rugged (4, 0 mm-verified), FortiGate 50G (3, 0 mm-verified), FortiManager (3, 3 mm-verified), FortiADC (2, 0 mm-verified), FortiAuthenticator (2, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Fortinet Official Data Sheets CDN (www.fortinet.com/content/dam/fortinet/assets/data-sheets/*.pdf) [ok]; Archived Official Fortinet Data Sheets via Internet Archive Wayback Machine [ok]; Fortinet Document Library Hardware Guides (docs.fortinet.com) [ok]; Fortinet Support Portal Product Life Cycle (support.fortinet.com) [partial]
- **Gap:** Legacy B/C/D/E FortiGate generations and FortiAnalyzer/FortiManager/FortiADC/FortiWeb appliances only partially represented in devicetype-library.
- **Gap:** Fortinet gates exact hardware End-of-Order (EOO) and End-of-Support (EOSL) dates behind authenticated support.fortinet.com login; models not listed in the live Fortinet Product Matrix (including legacy E-series FG-100E/200E and superseded F/G models) carry lifecycle.status='UNVERIFIED' with null dates rather than relying on unverified third-party EOSL trackers.
- **Gap:** 8 additional verified Fortinet models added from official datasheets (FG-4200F, FG-6500F, FAZ-200F/800G/3000G, FMG-200G/1000F/3000G) carry empty components ({}) until per-port NetBox component extraction is completed.
- **Gap:** Remaining 161 baseline Fortinet DTL devices (FortiAPs, FortiWeb, FortiProxy, FortiGate D/E/G sub-variants, FortiSwitch PoE/FPOE/D/G variants) and 8 PSU modules retain T0/UNVERIFIED dimensions pending Batch 2 enrichment.

### FS (`fs`)
- **Top families:** S58 (7, 0 mm-verified), S39 (5, 0 mm-verified), FHD-1 (4, 0 mm-verified), S34 (3, 0 mm-verified), C6 (2, 0 mm-verified), IES31 (2, 0 mm-verified), N85 (2, 0 mm-verified), S55 (2, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** Switches, FHD/FHX fiber panels, and transceiver/DAC lines partially covered.

### Generic (`generic`)
- **Top families:** Wall (5, 0 mm-verified), 48-port (4, 0 mm-verified), LC-48 (4, 0 mm-verified), LSH (4, 0 mm-verified), SC-24 (4, 0 mm-verified), 24-port (3, 0 mm-verified), Blanking (3, 0 mm-verified), SC-12 (3, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** Generic blanking panels, shelves, and 138 standard module-bay-types from devicetype-library.

### H3C (`h3c`)
- **Top families:** S12500X-AF (2, 2 mm-verified), S5130S (2, 2 mm-verified), S5560X (2, 2 mm-verified), S6850 (2, 2 mm-verified), S9850 (2, 2 mm-verified), UniServer R4900 (2, 2 mm-verified), S6520X (1, 1 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; H3C S5130S-EI Series Datasheet [ok]; H3C S5560X-EI Series Datasheet [ok]; H3C S6520X Series Datasheet [ok]; H3C S6850 Series Product & Datasheet [ok]; H3C S9850 Series Datasheet [ok]; H3C S12500X-AF Series Datasheet [ok]; H3C UniServer R4900 G5 Datasheet [ok]; H3C UniServer R4900 G6 Datasheet [ok]
- **Gap:** H3C has zero entries in devicetype-library; catalog relies on official H3C datasheets.
- **Gap:** H3C routers (CR16000/CR19000/MSR), firewalls (SecPath F1000/F5000), older S5120/S5500/S5800/S7500E generations, and UniServer G3/G4/R4700/R5300/R5500 models remain to be cataloged in subsequent batches.
- **Gap:** Detailed per-port interface component arrays for added H3C models require hardware manual port-table extraction.

### Hitachi Vantara (`hitachi`)
- **Top families:** Compute (3, 0 mm-verified), VSP E Series (3, 3 mm-verified), VSP 5000 Series (2, 2 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Hitachi Vantara VSP E Series Family Matrix [ok]; Hitachi Vantara VSP 5200/5600 Specification Table [ok]; Hitachi Vantara VSP 5000 Controller Chassis Hardware Overview [ok]
- **Gap:** Only 3 entries in devicetype-library; VSP G/F/E/5000/One Block storage arrays require official datasheet expansion.
- **Gap:** Legacy VSP G/F series, VSP One Block 20/24/26/28, and drive expansion boxes (DBN/DBS/DBL) remain to be cataloged.
- **Gap:** Existing devicetype-library Compute Blade 2000 / E55R3 / E55R4 mm dimensions remain UNVERIFIED.

### HPE (`hpe`)
- **Top families:** ProCurve (45, 0 mm-verified), FlexNetwork (34, 0 mm-verified), OfficeConnect (20, 0 mm-verified), HPE (19, 0 mm-verified), FlexFabric (18, 0 mm-verified), PROCURVE-19 (13, 0 mm-verified), HP (12, 0 mm-verified), ProLiant DL380 (9, 7 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; HPE QuickSpecs & Collateral Portal (www.hpe.com/psnow & /collaterals) [timeout]; HPE Support Center Public Document API (support.hpe.com) [ok]; HPE Community QuickSpecs & EOL Discussion Archive [partial]
- **Gap:** Legacy ProLiant G1-G6, Integrity, Moonshot, Cray EX/XC, and older MSA/EVA/3PAR/tape generations only partially represented in devicetype-library; mm dimensions require QuickSpecs verification where www.hpe.com/psnow blocks automated fetches.
- **Gap:** HPE does not publish a single public master JSON/CSV of all historical EOS/EOSL dates; many models (including Synergy 12000 Frame and current Gen11/Gen12 servers) have no announced EOSL date.
- **Gap:** HPE 3PAR legacy StoreServ 7000/10000/20000, Cray EX liquid-cooled supercomputer cabinets, Superdome Flex, and older ProCurve/Comware switch families require additional QuickSpecs passes for complete mm dimensions.
- **Gap:** Additional devices added from official QuickSpecs carry empty components ({}) until detailed per-port NetBox component extraction is completed in Phase 1/2.
- **Gap:** HPE Cray XD670 and BladeSystem c3000 exact unboxed weights vary widely by cooling/blade configuration and remain UNVERIFIED pending SKU-specific datasheet extraction.

### Huawei (`huawei`)
- **Top families:** S57 (30, 0 mm-verified), S67 (11, 0 mm-verified), CE68 (9, 1 mm-verified), NE80 (6, 2 mm-verified), AIRENGINE57 (5, 0 mm-verified), AIRENGINE67 (3, 0 mm-verified), ATN91 (3, 0 mm-verified), CE88 (3, 1 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Huawei Info-Finder CE6881 Hardware Center [ok]; Huawei Info-Finder CE6885-48YS8CQ [ok]; Huawei Info-Finder CE8850-64CQ-EI Hardware Center [ok]; Huawei NetEngine 8000 F1A Product Documentation [ok]; Huawei NetEngine 8000 M8 Info-Finder [ok]
- **Gap:** FusionServer, OceanStor, CloudEngine, and NetEngine full generations sparsely represented in devicetype-library.

### Inspur (`inspur`)
- **Top families:** NF5280 (2, 2 mm-verified), NF51 (1, 1 mm-verified), NF5468 (1, 1 mm-verified), NF5488 (1, 1 mm-verified), NF82 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Inspur NF5180M6 Technical White Paper [ok]; IEIT Systems (Inspur) NF5280M6 Product Specifications [ok]; IEIT Systems (Inspur) NF5280M7 Product Specifications [ok]; IEIT Systems (Inspur) NF5468M6 Product Specifications [ok]; IEIT Systems (Inspur) NF5488A5 Product Specifications [ok]
- **Gap:** Only 2 entries in devicetype-library; NF5180/NF5280/NF5468/NF5488 M5-M7 families require official datasheet expansion.
- **Gap:** Legacy M4/M5 server generations (NF5180M5, NF5280M5) and newer M7/M8 AI systems (NF5688M6/M7, NF5468M7) remain to be added.

### Intel (`intel`)
- **Top families:** H23 (2, 0 mm-verified), NUC11 (2, 0 mm-verified), CD1 (1, 0 mm-verified), HNS26 (1, 0 mm-verified), NUC8 (1, 0 mm-verified), R12 (1, 0 mm-verified), R13 (1, 0 mm-verified), R23 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** Server systems and NIC module-types require dimension verification.

### Juniper (`juniper`)
- **Top families:** QFX51 (45, 3 mm-verified), QFX52 (43, 0 mm-verified), EX44 (20, 1 mm-verified), EX43 (19, 0 mm-verified), EX41 (15, 0 mm-verified), EX40 (10, 0 mm-verified), EX23 (9, 0 mm-verified), EX45 (9, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Juniper HCT QFX5120-48Y Hardware Specs [ok]; Juniper HCT QFX5120-32C Hardware Specs [ok]; Juniper HCT QFX5130-32CD Hardware Specs [ok]; Juniper HCT EX4400 Hardware Specs [ok]; Juniper HCT MX204 Hardware Specs [ok]; Juniper HCT MX480 Hardware Specs [ok]; Juniper HCT SRX4600 Hardware Specs [ok]
- **Gap:** Legacy EOL M/T/EX/MX/SRX series and older PIC/MIC modules partially missing.

### Lantronix (`lantronix`)
- **Top families:** SLC80 (32, 0 mm-verified), SLC90 (20, 0 mm-verified), EMG85 (10, 0 mm-verified), SLC81 (8, 0 mm-verified), EMG75 (5, 0 mm-verified), LANTRONIX-50 (2, 0 mm-verified), SLC82 (2, 0 mm-verified), ETS16 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** mm dimensions require datasheet verification.

### Legrand / Chatsworth / Conteg (`legrand-chatsworth-conteg`)
- **Top families:** 12816-701 (1, 0 mm-verified), 6ACT8A (1, 0 mm-verified), J06 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** CPI GlobalFrame/ZetaFrame and Legrand Nexpand cabinets require expansion.

### Lenovo / IBM (`lenovo-ibm`)
- **Top families:** System (6, 0 mm-verified), ThinkSystem SR650 (4, 1 mm-verified), ThinkCentre (3, 0 mm-verified), ThinkSystem SR630 (3, 1 mm-verified), BladeCenter (2, 0 mm-verified), FlashSystem (2, 0 mm-verified), SAN (2, 0 mm-verified), System x (2, 2 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Lenovo Press ThinkSystem SR630 V3 Product Guide [ok]; Lenovo Press ThinkSystem SR650 V3 Product Guide [ok]; Lenovo Press ThinkSystem SR675 V3 Product Guide [ok]; Lenovo Press IBM System x3650 M4 Product Guide [ok]; Lenovo Press IBM System x3550 M4 Product Guide [ok]
- **Gap:** Legacy IBM System x, BladeCenter, Flex System, and full ThinkSystem V1-V4 generations under-represented in devicetype-library.
- **Gap:** Legacy IBM BladeCenter H/S, Flex System Enterprise Chassis, System x M2/M3, and ThinkSystem V4/SR850 V3/SR860 V3/SR950 V3 remain to be expanded.

### Leviton (`leviton`)
- **Top families:** 24 (1, 0 mm-verified), 48 (1, 0 mm-verified), 5R1UM-F03 (1, 0 mm-verified), 5R2UM-F06 (1, 0 mm-verified), 5R3UM-F09 (1, 0 mm-verified), 5R3UM-F12 (1, 0 mm-verified), 69270-U24 (1, 0 mm-verified), 69270-U48 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** Opt-X UHDX/SDX fiber enclosures and QuickPort panels require dimension verification.

### MikroTik (`mikrotik`)
- **Top families:** hAP (12, 1 mm-verified), CCR10 (9, 0 mm-verified), RB20 (6, 0 mm-verified), CRS32 (4, 0 mm-verified), cAP (4, 1 mm-verified), wAP (4, 0 mm-verified), CRS12 (3, 0 mm-verified), CRS31 (3, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; MikroTik Product Catalog & Specification Pages (mikrotik.com/product/*) [ok]; MikroTik Official Product Brochures & Dimension Sheets (cdn.mikrotik.com) [ok]
- **Gap:** Older discontinued RouterBOARD/hEX/wireless SKUs from mikrotik.com sitemap require batch-by-batch datasheet extraction beyond devicetype-library baseline.
- **Gap:** MikroTik product pages do not consistently publish net device weights; models without DTL weight retain weight.status='UNVERIFIED' pending brochure/shipping-weight verification.
- **Gap:** MikroTik marks retired hardware as 'Discontinued' on product pages without publishing formal calendar EOS/EOL dates; discontinued CCR1000 models are recorded with lifecycle.status='eos' and null dates.
- **Gap:** Remaining 95 baseline MikroTik models (older RB2011/RB951/SXT/wAP/hAP/CRS1xx/2xx variants and 8 PSU/PoE modules) retain T0/UNVERIFIED dimensions pending Batch 2 enrichment.

### NetApp (`netapp`)
- **Top families:** AFF (5, 0 mm-verified), AFF A-Series (4, 4 mm-verified), FAS27 (4, 0 mm-verified), E28 (3, 0 mm-verified), AFF-C60 (2, 0 mm-verified), FAS26 (2, 0 mm-verified), FAS28 (2, 0 mm-verified), FAS82 (2, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; NetApp AFF A250 Hardware Overview [ok]; NetApp AFF A400 Hardware Overview [ok]; NetApp AFF A800 Hardware Overview [ok]; NetApp AFF A900 Hardware Overview [ok]; NetApp FAS2700 Hardware Overview [ok]; NetApp FAS8300 Key Specifications [ok]; NetApp Disk Shelves Specifications [ok]
- **Gap:** Legacy FAS2000/3000/6000/8000, AFF A-Series/C-Series, DS224C/DS460C disk shelves partially missing.
- **Gap:** Newer AFF A1K/A70/A90/C250/C400/C800, FAS500f/FAS9500, and DS460C/NS224 shelf mm dimensions remain to be added/verified.

### Nokia (`nokia`)
- **Top families:** 7750 (14, 1 mm-verified), 7220 (10, 0 mm-verified), OS64 (9, 0 mm-verified), OS68 (8, 0 mm-verified), 7210 (7, 0 mm-verified), 7250 (5, 2 mm-verified), OS69 (4, 0 mm-verified), OAW-47 (2, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Nokia 7750 SR-1 Datasheet [ok]; Nokia 7750 SR-s Series Datasheet [ok]; Nokia 7250 IXR-s Datasheet [ok]; Nokia 7250 IXR-e3 Datasheet [ok]
- **Gap:** Full 7750 SR / 7250 IXR / 7210 SAS MDA/IMM/IOM combinations partially missing.

### NVIDIA / Mellanox (`nvidia-mellanox`)
- **Top families:** SX60 (8, 0 mm-verified), DGX (4, 3 mm-verified), SX10 (4, 0 mm-verified), Jetson (1, 0 mm-verified), MSN21 (1, 0 mm-verified), MSN27 (1, 0 mm-verified), QM87 (1, 0 mm-verified), Quantum-2 (1, 1 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; NVIDIA DGX A100 Datasheet [ok]; NVIDIA DGX H100 User Guide [ok]; NVIDIA DGX B200 User Guide [ok]; NVIDIA Spectrum-2 SN3000 Hardware Specifications [ok]; NVIDIA Spectrum-3 SN4000 Hardware User Manual [ok]; NVIDIA Spectrum-4 SN5000 Hardware Specifications [ok]; NVIDIA Quantum-2 QM9700 Hardware Specifications [ok]
- **Gap:** DGX A100/H100/H200/B200/GB200 NVL72, Spectrum-4, and Quantum-2/X800 switches partially missing from devicetype-library.
- **Gap:** DGX H200, DGX GB200 NVL72 liquid-cooled rack-scale system, and Quantum-X800 (Q3400) remain to be added.

### Opengear (`opengear`)
- **Top families:** OM22 (24, 2 mm-verified), CM81 (8, 2 mm-verified), OM12 (8, 0 mm-verified), IM72 (7, 1 mm-verified), CM71 (6, 1 mm-verified), ACM70 (4, 0 mm-verified), CM80 (4, 0 mm-verified), OM13 (4, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Opengear OM2000 Operations Manager Datasheet [ok]; Opengear CM8100-10G Datasheet [ok]; Opengear CM8100 Datasheet [ok]; Opengear CM7100 Datasheet [ok]; Opengear IM7200 Datasheet [ok]
- **Gap:** mm dimensions require datasheet verification across OM/CM/IM/ACM families.

### Palo Alto Networks (`palo-alto-networks`)
- **Top families:** ION (11, 0 mm-verified), PA-45 (6, 0 mm-verified), PA-54 (6, 2 mm-verified), PA-41 (5, 0 mm-verified), PA-50 (5, 0 mm-verified), PA-52 (5, 1 mm-verified), PAN-1 (5, 0 mm-verified), PA-15 (4, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Palo Alto Networks PA-400 Physical Specifications [ok]; Palo Alto Networks PA-1400 Physical Specifications [ok]; Palo Alto Networks PA-3400 Physical Specifications [ok]; Palo Alto Networks PA-5200 Physical Specifications [ok]; Palo Alto Networks PA-5400 Physical Specifications [ok]; Palo Alto Networks PA-7000 Physical Specifications [ok]
- **Gap:** Legacy PA-200/500/2000/3000/4000/5000 EOL appliances partially missing.

### Panduit (`panduit`)
- **Top families:** Opticom (22, 1 mm-verified), Mini-Com (18, 3 mm-verified), Cat (3, 0 mm-verified), FMT2 (3, 0 mm-verified), DP5 (2, 0 mm-verified), FMT1 (2, 0 mm-verified), G6 (2, 0 mm-verified), Quicknet (2, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Panduit Mini-Com All Metal Shielded Modular Patch Panels (CP48BLY / CP24BLY) [ok]; Panduit Copper Cabling Systems Selection Guide (CP24BLY / CP48BLY / CPA48BLY) [ok]; Panduit DP486X88TGY Cat 6A 48-Port Punchdown Patch Panel Specification [ok]; Panduit Opticom FCE1U 1RU Fiber Cassette Enclosure Specification [ok]; Panduit PatchLink Horizontal Cable Manager Selection Guide (WMPF1E) [ok]; Panduit R2P & R4P Open Frame Rack Systems Specification [ok]; Panduit R4P 4-Post Rack System Specification Sheet [ok]
- **Gap:** Additional NetRunner/PatchRunner cable managers and HD Flex ODF enclosures require expansion.

### Pure Storage (`pure-storage`)
- **Top families:** FlashArray //X (3, 0 mm-verified), FlashBlade //S (2, 0 mm-verified), FlashArray //C (1, 1 mm-verified), FlashArray //E (1, 1 mm-verified), FlashBlade //E (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Pure Storage FlashArray//X Datasheet [ok]; Pure Storage FlashArray//C Product Page [ok]; Pure Storage FlashArray//E Product Page [ok]; Pure Storage FlashBlade//S Datasheet [ok]; Pure Storage FlashBlade//E Datasheet [ok]
- **Gap:** Pure Storage has zero entries in devicetype-library; catalog built from official FlashArray/FlashBlade specifications.
- **Gap:** Legacy FlashArray//M, //X10, //X20, //XL (5U), DirectFlash expansion shelves, and original 4U FlashBlade (FB1) chassis remain to be cataloged in subsequent batches.
- **Gap:** Detailed controller/DFM bay and port layouts require Pure Storage hardware installation guide extraction.

### QNAP (`qnap`)
- **Top families:** TS-43 (8, 0 mm-verified), TS-45 (5, 0 mm-verified), TS-46 (5, 0 mm-verified), TS-23 (4, 0 mm-verified), TS-25 (4, 0 mm-verified), TS-87 (4, 0 mm-verified), TS-12 (3, 0 mm-verified), TS-16 (2, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** mm dimensions require datasheet verification.

### Raritan (`raritan`)
- **Top families:** PX3 (18, 0 mm-verified), DSX2 (3, 0 mm-verified), PX4 (3, 0 mm-verified), PX2 (2, 0 mm-verified), DKX3 (1, 0 mm-verified), T17 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** PX3/PX4 PDU physical dimensions require datasheet verification.

### Rittal (`rittal`)
- **Top families:** DK (8, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** VX IT / TS IT cabinets and Liquid Cooling Package (LCP) units partially covered.

### Server Technology (`server-technology`)
- **Top families:** C2 (5, 0 mm-verified), C1 (1, 0 mm-verified), PRO3 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** PRO2/PRO3X/PRO4X rack PDUs require datasheet expansion.

### Siemon (`siemon`)
- **Top families:** 24-port (4, 0 mm-verified), 48-port (4, 0 mm-verified), 32-port (2, 0 mm-verified), 96-port (2, 0 mm-verified), 16-port (1, 0 mm-verified), RIC3 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** Patch panels and LightHouse/RIC fiber enclosures require mm dimension verification.

### Smartoptics (`smartoptics`)
- **Top families:** DCP-2 (1, 0 mm-verified), DCP-M40-PAM4-ER (1, 0 mm-verified), DCP-M40-PAM4-ER+ (1, 0 mm-verified), H-CHASSI-1RU (1, 0 mm-verified), H-MD-32-9140-9605 (1, 0 mm-verified), H-MD-40-921-960 (1, 0 mm-verified), M-38 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** Optical DWDM mux/transponder dimensions require verification.

### SonicWall (`sonicwall`)
- **Top families:** NSa (10, 0 mm-verified), TZ30 (3, 0 mm-verified), TZ57 (3, 0 mm-verified), NSsp (2, 0 mm-verified), TZ25 (2, 0 mm-verified), TZ27 (2, 0 mm-verified), TZ35 (2, 0 mm-verified), TZ37 (2, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** mm dimensions require datasheet verification.

### Sophos (`sophos`)
- **Top families:** XGS (13, 0 mm-verified), XG (6, 0 mm-verified), SD-RED (2, 0 mm-verified), AP6 (1, 0 mm-verified), APX32 (1, 0 mm-verified), APX53 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** mm dimensions require datasheet verification.

### Supermicro (`supermicro`)
- **Top families:** Motherboard (13, 0 mm-verified), SYS-20 (11, 0 mm-verified), SuperStorage (10, 2 mm-verified), SYS-10 (7, 0 mm-verified), SYS-60 (7, 0 mm-verified), AS-11 (4, 0 mm-verified), BigTwin (3, 3 mm-verified), Hyper SuperServer (3, 3 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Supermicro Official Product Pages & Datasheets (www.supermicro.com) [blocked_waf]; Supermicro Official SuperBlade & Chassis PDF Manuals (www.supermicro.com/datasheet & /manuals) [blocked_waf]
- **Gap:** Supermicro reuses ~150-250 CSE chassis across thousands of SuperServer/SuperBlade/GPU board SKUs; www.supermicro.com enforces Akamai WAF blocking automated crawlers.
- **Gap:** Supermicro does not publish a public centralized EOS/EOL date feed; lifecycle dates for legacy X10/X11 systems require distributor/EOL bulletin lookup and remain UNVERIFIED unless explicitly confirmed.
- **Gap:** Supermicro catalog spans thousands of SKU permutations across X9-X14 and H11-H14 (Hyper, CloudDC, Ultra, BigTwin, FatTwin, MicroCloud, SuperBlade, GPU HGX/MGX, SuperStorage, CSE chassis); Phase 1 covers flagship representatives across every chassis archetype.
- **Gap:** Additional devices added from official Supermicro specs carry empty components ({}) until detailed per-port NetBox component extraction is completed in Phase 1/2.
- **Gap:** SuperBlade SBE-610J-822 and 90-bay CSE-946ED-R2KJBOD unboxed net weights vary by populated blades/drives (only gross packaged weight published for CSE-946ED) and remain UNVERIFIED.

### Synology (`synology`)
- **Top families:** RS24 (7, 0 mm-verified), DS18 (6, 0 mm-verified), DS21 (6, 0 mm-verified), DS15 (4, 0 mm-verified), RS36 (4, 0 mm-verified), RS81 (4, 0 mm-verified), RS82 (4, 0 mm-verified), RS12 (3, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** mm dimensions require datasheet verification.

### Ubiquiti (`ubiquiti`)
- **Top families:** UniFi (101, 5 mm-verified), Unifi (18, 0 mm-verified), EdgeRouter (11, 0 mm-verified), EdgeSwitch (9, 0 mm-verified), U7 (9, 0 mm-verified), AC (7, 0 mm-verified), Rocket (7, 0 mm-verified), U6 (7, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]; Ubiquiti TechSpecs UDM-Pro [ok]; Ubiquiti TechSpecs UDM-Pro-Max [ok]; Ubiquiti TechSpecs USW-Pro-Aggregation [ok]; Ubiquiti TechSpecs USW-Pro-Max-48-PoE [ok]; Ubiquiti TechSpecs USW-Enterprise-48-PoE [ok]
- **Gap:** Legacy EdgeSwitch/EdgeRouter/airFiber SKUs partially missing mm depth verification.

### Vertiv (`vertiv`)
- **Top families:** ACS80 (6, 0 mm-verified), VP5 (4, 0 mm-verified), VP95 (3, 0 mm-verified), VP7 (2, 0 mm-verified), GXT5 (1, 0 mm-verified), MG01 (1, 0 mm-verified), MPUIQ-VMCHS (1, 0 mm-verified), SA1 (1, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** Liebert CRAC/CRAH/CDU, Geist rPDUs, and VR racks under-represented in devicetype-library.

### WTI (`wti`)
- **Top families:** REM-4 (17, 0 mm-verified), CPM-80 (12, 0 mm-verified), REM-0 (12, 0 mm-verified), CPM-16 (4, 0 mm-verified), VMR-8 (4, 0 mm-verified), DSM-24 (3, 0 mm-verified), DSM-40 (3, 0 mm-verified), DSM-8 (3, 0 mm-verified)
- **Sources checked:** netbox-community/devicetype-library@9ebe32181457 [ok]
- **Gap:** mm dimensions require datasheet verification.
