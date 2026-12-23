"""Canonical datacenter vendor registry mapping 3DNetbox vendors to upstream sources."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VendorSpec:
    """Definition of a canonical datacenter vendor."""

    slug: str
    name: str
    group: str  # "flagship" | "other_hardware" | "power_rack_passive" | "generic"
    dtl_dirs: tuple[str, ...]
    aliases: tuple[str, ...] = ()
    default_gaps: tuple[str, ...] = ()


# Covers every vendor explicitly listed in AGENTS.md plus major datacenter/network/power/rack
# vendors present in netbox-community/devicetype-library (excluding CCTV/camera-only brands).
VENDOR_REGISTRY: tuple[VendorSpec, ...] = (
    # --- Flagship 6 vendors (AGENTS.md <scope_hardware>) ---
    VendorSpec(
        slug="hpe",
        name="HPE",
        group="flagship",
        dtl_dirs=("HPE", "HP", "3Com"),
        aliases=("Hewlett Packard Enterprise", "HP", "Aruba", "ProCurve", "3Com", "HPE Cray"),
        default_gaps=(
            "Legacy ProLiant G1-G6, Integrity, Moonshot, Cray EX/XC, and older MSA/EVA/3PAR/tape "
            "generations only partially represented in devicetype-library; mm dimensions require "
            "QuickSpecs verification where www.hpe.com/psnow blocks automated fetches.",
        ),
    ),
    VendorSpec(
        slug="dell",
        name="Dell",
        group="flagship",
        dtl_dirs=("Dell",),
        aliases=("Dell EMC", "Dell Technologies", "Force10", "EqualLogic", "Compellent", "EMC"),
        default_gaps=(
            "Legacy PowerEdge 9G-13G, Force10, EqualLogic, Compellent, PowerVault, Unity, and "
            "PowerStore generations under-represented in devicetype-library; www.dell.com enforces "
            "Akamai WAF blocking automated crawlers.",
        ),
    ),
    VendorSpec(
        slug="supermicro",
        name="Supermicro",
        group="flagship",
        dtl_dirs=("Supermicro",),
        aliases=("Super Micro Computer",),
        default_gaps=(
            "Supermicro reuses ~150-250 CSE chassis across thousands of SuperServer/SuperBlade/GPU "
            "board SKUs; www.supermicro.com enforces Akamai WAF blocking automated crawlers.",
        ),
    ),
    VendorSpec(
        slug="cisco",
        name="Cisco",
        group="flagship",
        dtl_dirs=("Cisco",),
        aliases=("Cisco Systems", "Meraki", "Cisco Meraki"),
        default_gaps=(
            "Legacy Catalyst 2960/3560/3750/4500/6500, 7600, CRS, older ASA/ISR/MDS, and newer "
            "UCS X-Series / Catalyst 9000X SKUs only partially covered in devicetype-library; "
            "www.cisco.com blocks bare automated HTTP fetches via Akamai WAF.",
        ),
    ),
    VendorSpec(
        slug="mikrotik",
        name="MikroTik",
        group="flagship",
        dtl_dirs=("MikroTik",),
        aliases=("MikroTikls", "RouterBOARD"),
        default_gaps=(
            "Older discontinued RouterBOARD/hEX/wireless SKUs from mikrotik.com sitemap require "
            "batch-by-batch datasheet extraction beyond devicetype-library baseline.",
        ),
    ),
    VendorSpec(
        slug="fortinet",
        name="Fortinet",
        group="flagship",
        dtl_dirs=("Fortinet",),
        aliases=("FortiGate", "FortiSwitch", "FortiAnalyzer", "FortiManager"),
        default_gaps=(
            "Legacy B/C/D/E FortiGate generations and FortiAnalyzer/FortiManager/FortiADC/FortiWeb "
            "appliances only partially represented in devicetype-library.",
        ),
    ),
    # --- Other datacenter hardware vendors (AGENTS.md <scope_hardware>) ---
    VendorSpec(
        slug="juniper",
        name="Juniper",
        group="other_hardware",
        dtl_dirs=("Juniper",),
        aliases=("Juniper Networks",),
        default_gaps=("Legacy EOL M/T/EX/MX/SRX series and older PIC/MIC modules partially missing.",),
    ),
    VendorSpec(
        slug="arista",
        name="Arista",
        group="other_hardware",
        dtl_dirs=("Arista",),
        aliases=("Arista Networks",),
        default_gaps=("Older 7124/7150/7500E EOL chassis and newer 7800R4/7060X6 variants partially missing.",),
    ),
    VendorSpec(
        slug="huawei",
        name="Huawei",
        group="other_hardware",
        dtl_dirs=("Huawei",),
        aliases=("Huawei Technologies",),
        default_gaps=(
            "FusionServer, OceanStor, CloudEngine, and NetEngine full generations sparsely represented in devicetype-library.",
        ),
    ),
    VendorSpec(
        slug="h3c",
        name="H3C",
        group="other_hardware",
        dtl_dirs=(),
        aliases=("New H3C Technologies",),
        default_gaps=("H3C has zero entries in devicetype-library; catalog relies on official H3C datasheets.",),
    ),
    VendorSpec(
        slug="nokia",
        name="Nokia",
        group="other_hardware",
        dtl_dirs=("Nokia", "Alcatel-Lucent"),
        aliases=("Alcatel-Lucent", "Nokia Networks"),
        default_gaps=("Full 7750 SR / 7250 IXR / 7210 SAS MDA/IMM/IOM combinations partially missing.",),
    ),
    VendorSpec(
        slug="extreme-networks",
        name="Extreme Networks",
        group="other_hardware",
        dtl_dirs=("Extreme Networks",),
        aliases=("Extreme", "Brocade VDX/SLX (acquired)", "Avaya/Nortel ERS (acquired)"),
        default_gaps=("Legacy Summit/BlackDiamond/Avaya ERS models partially missing.",),
    ),
    VendorSpec(
        slug="brocade",
        name="Brocade",
        group="other_hardware",
        dtl_dirs=("Brocade",),
        aliases=("Brocade Communications", "Broadcom Brocade SAN"),
        default_gaps=(
            "Fibre Channel SAN switches & directors (G610/G620/G720/X6/X7/DCX) heavily under-represented in devicetype-library.",
        ),
    ),
    VendorSpec(
        slug="palo-alto-networks",
        name="Palo Alto Networks",
        group="other_hardware",
        dtl_dirs=("Palo Alto Networks",),
        aliases=("Palo Alto",),
        default_gaps=("Legacy PA-200/500/2000/3000/4000/5000 EOL appliances partially missing.",),
    ),
    VendorSpec(
        slug="check-point",
        name="Check Point",
        group="other_hardware",
        dtl_dirs=("Check Point",),
        aliases=("Check Point Software",),
        default_gaps=("Legacy 4000/12000/21000 and newest Quantum Force generations partially missing.",),
    ),
    VendorSpec(
        slug="f5",
        name="F5",
        group="other_hardware",
        dtl_dirs=("F5",),
        aliases=("F5 Networks", "BIG-IP"),
        default_gaps=("Legacy BIG-IP 1600/3600/6900/8900/VIPRION blades and newest VELOS/rSeries partially missing.",),
    ),
    VendorSpec(
        slug="a10",
        name="A10",
        group="other_hardware",
        dtl_dirs=("A10",),
        aliases=("A10 Networks", "Thunder"),
        default_gaps=(
            "Only 2 models in devicetype-library; AX and Thunder ADC/CGN/CFW families require official datasheet expansion.",
        ),
    ),
    VendorSpec(
        slug="ubiquiti",
        name="Ubiquiti",
        group="other_hardware",
        dtl_dirs=("Ubiquiti",),
        aliases=("Ubiquiti Networks", "UniFi", "EdgeMAX"),
        default_gaps=("Legacy EdgeSwitch/EdgeRouter/airFiber SKUs partially missing mm depth verification.",),
    ),
    VendorSpec(
        slug="lenovo-ibm",
        name="Lenovo / IBM",
        group="other_hardware",
        dtl_dirs=("Lenovo", "IBM"),
        aliases=("Lenovo", "IBM", "System x", "ThinkSystem", "ThinkAgile", "BladeCenter", "Flex System"),
        default_gaps=(
            "Legacy IBM System x, BladeCenter, Flex System, and full ThinkSystem V1-V4 generations under-represented in devicetype-library.",
        ),
    ),
    VendorSpec(
        slug="inspur",
        name="Inspur",
        group="other_hardware",
        dtl_dirs=("Inspur",),
        aliases=("Inspur Information", "IEIT Systems"),
        default_gaps=(
            "Only 2 entries in devicetype-library; NF5180/NF5280/NF5468/NF5488 M5-M7 families require official datasheet expansion.",
        ),
    ),
    VendorSpec(
        slug="netapp",
        name="NetApp",
        group="other_hardware",
        dtl_dirs=("NetApp",),
        aliases=("NetApp AFF/FAS/E-Series/StorageGRID",),
        default_gaps=(
            "Legacy FAS2000/3000/6000/8000, AFF A-Series/C-Series, DS224C/DS460C disk shelves partially missing.",
        ),
    ),
    VendorSpec(
        slug="pure-storage",
        name="Pure Storage",
        group="other_hardware",
        dtl_dirs=(),
        aliases=("Pure Storage FlashArray", "Pure Storage FlashBlade"),
        default_gaps=(
            "Pure Storage has zero entries in devicetype-library; catalog built from official FlashArray/FlashBlade specifications.",
        ),
    ),
    VendorSpec(
        slug="hitachi",
        name="Hitachi Vantara",
        group="other_hardware",
        dtl_dirs=("HITACHI",),
        aliases=("Hitachi", "HDS", "Hitachi Vantara VSP"),
        default_gaps=(
            "Only 3 entries in devicetype-library; VSP G/F/E/5000/One Block storage arrays require official datasheet expansion.",
        ),
    ),
    VendorSpec(
        slug="nvidia-mellanox",
        name="NVIDIA / Mellanox",
        group="other_hardware",
        dtl_dirs=("Nvidia", "Mellanox"),
        aliases=("NVIDIA", "Mellanox", "Cumulus", "DGX", "Quantum", "Spectrum"),
        default_gaps=(
            "DGX A100/H100/H200/B200/GB200 NVL72, Spectrum-4, and Quantum-2/X800 switches partially missing from devicetype-library.",
        ),
    ),
    VendorSpec(
        slug="opengear",
        name="Opengear",
        group="other_hardware",
        dtl_dirs=("Opengear",),
        aliases=("Digi Opengear",),
        default_gaps=("mm dimensions require datasheet verification across OM/CM/IM/ACM families.",),
    ),
    # --- Additional datacenter hardware vendors discovered in devicetype-library ---
    VendorSpec(
        slug="ciena",
        name="Ciena",
        group="other_hardware",
        dtl_dirs=("Ciena",),
        aliases=("Ciena Optical",),
        default_gaps=("mm dimensions require Ciena hardware manual verification.",),
    ),
    VendorSpec(
        slug="allied-telesis",
        name="Allied Telesis",
        group="other_hardware",
        dtl_dirs=("Allied Telesis",),
        default_gaps=("mm dimensions require vendor datasheet verification.",),
    ),
    VendorSpec(
        slug="edgecore",
        name="Edgecore",
        group="other_hardware",
        dtl_dirs=("Edgecore",),
        aliases=("Edgecore Networks", "Accton"),
        default_gaps=("Additional OCP/SONiC whitebox switches require datasheet expansion.",),
    ),
    VendorSpec(
        slug="synology",
        name="Synology",
        group="other_hardware",
        dtl_dirs=("Synology",),
        default_gaps=("mm dimensions require datasheet verification.",),
    ),
    VendorSpec(
        slug="qnap",
        name="QNAP",
        group="other_hardware",
        dtl_dirs=("QNAP",),
        default_gaps=("mm dimensions require datasheet verification.",),
    ),
    VendorSpec(
        slug="sonicwall",
        name="SonicWall",
        group="other_hardware",
        dtl_dirs=("SonicWall",),
        default_gaps=("mm dimensions require datasheet verification.",),
    ),
    VendorSpec(
        slug="sophos",
        name="Sophos",
        group="other_hardware",
        dtl_dirs=("Sophos",),
        default_gaps=("mm dimensions require datasheet verification.",),
    ),
    VendorSpec(
        slug="avocent",
        name="Avocent",
        group="other_hardware",
        dtl_dirs=("Avocent",),
        aliases=("Vertiv Avocent",),
        default_gaps=("KVM drawers and ACS console servers require mm dimension verification.",),
    ),
    VendorSpec(
        slug="wti",
        name="WTI",
        group="other_hardware",
        dtl_dirs=("WTI",),
        aliases=("Western Telematic",),
        default_gaps=("mm dimensions require datasheet verification.",),
    ),
    VendorSpec(
        slug="lantronix",
        name="Lantronix",
        group="other_hardware",
        dtl_dirs=("Lantronix",),
        default_gaps=("mm dimensions require datasheet verification.",),
    ),
    VendorSpec(
        slug="smartoptics",
        name="Smartoptics",
        group="other_hardware",
        dtl_dirs=("Smartoptics",),
        default_gaps=("Optical DWDM mux/transponder dimensions require verification.",),
    ),
    VendorSpec(
        slug="intel",
        name="Intel",
        group="other_hardware",
        dtl_dirs=("Intel",),
        default_gaps=("Server systems and NIC module-types require dimension verification.",),
    ),
    VendorSpec(
        slug="broadcom",
        name="Broadcom",
        group="other_hardware",
        dtl_dirs=("Broadcom Corporation", "Qlogic"),
        aliases=("Broadcom Corporation", "QLogic", "Emulex"),
        default_gaps=("HBA/NIC module-types only in devicetype-library.",),
    ),
    # --- Power, Racks & Passive Infrastructure Vendors ---
    VendorSpec(
        slug="apc-schneider",
        name="APC / Schneider Electric",
        group="power_rack_passive",
        dtl_dirs=("APC", "Schneider Electric"),
        aliases=("APC", "Schneider Electric", "NetShelter", "Symmetra", "Smart-UPS"),
        default_gaps=(
            "download.schneider-electric.com PDFs return 403 to bare curl; se.com product pages accessible.",
        ),
    ),
    VendorSpec(
        slug="eaton",
        name="Eaton",
        group="power_rack_passive",
        dtl_dirs=("Eaton",),
        aliases=("Eaton Tripp Lite",),
        default_gaps=("Additional ePDU G3/G4, 9PX/93PM UPS, and rack enclosures require datasheet expansion.",),
    ),
    VendorSpec(
        slug="vertiv",
        name="Vertiv",
        group="power_rack_passive",
        dtl_dirs=("Vertiv",),
        aliases=("Liebert", "Geist", "Knurr"),
        default_gaps=("Liebert CRAC/CRAH/CDU, Geist rPDUs, and VR racks under-represented in devicetype-library.",),
    ),
    VendorSpec(
        slug="raritan",
        name="Raritan",
        group="power_rack_passive",
        dtl_dirs=("Raritan",),
        aliases=("Legrand Raritan",),
        default_gaps=("PX3/PX4 PDU physical dimensions require datasheet verification.",),
    ),
    VendorSpec(
        slug="server-technology",
        name="Server Technology",
        group="power_rack_passive",
        dtl_dirs=("Server Technology",),
        aliases=("Legrand Server Technology",),
        default_gaps=("PRO2/PRO3X/PRO4X rack PDUs require datasheet expansion.",),
    ),
    VendorSpec(
        slug="cyberpower",
        name="CyberPower",
        group="power_rack_passive",
        dtl_dirs=("CyberPower",),
        default_gaps=("mm dimensions require datasheet verification.",),
    ),
    VendorSpec(
        slug="rittal",
        name="Rittal",
        group="power_rack_passive",
        dtl_dirs=("Rittal",),
        default_gaps=("VX IT / TS IT cabinets and Liquid Cooling Package (LCP) units partially covered.",),
    ),
    VendorSpec(
        slug="panduit",
        name="Panduit",
        group="power_rack_passive",
        dtl_dirs=("Panduit",),
        default_gaps=("Additional NetRunner/PatchRunner cable managers and HD Flex ODF enclosures require expansion.",),
    ),
    VendorSpec(
        slug="commscope",
        name="CommScope",
        group="power_rack_passive",
        dtl_dirs=("CommScope",),
        aliases=("SYSTIMAX", "NETCONNECT", "Propel", "FACT ODF"),
        default_gaps=("FACT/NG4/Propel ODF racks and panels require datasheet expansion.",),
    ),
    VendorSpec(
        slug="corning",
        name="Corning",
        group="power_rack_passive",
        dtl_dirs=("Corning",),
        aliases=("Corning Optical Communications", "EDGE", "CCH", "Centrix ODF"),
        default_gaps=("Centrix ODF frames and CCH/EDGE8 cassette variants partially covered.",),
    ),
    VendorSpec(
        slug="fs",
        name="FS",
        group="power_rack_passive",
        dtl_dirs=("FS",),
        aliases=("FS.com",),
        default_gaps=("Switches, FHD/FHX fiber panels, and transceiver/DAC lines partially covered.",),
    ),
    VendorSpec(
        slug="siemon",
        name="Siemon",
        group="power_rack_passive",
        dtl_dirs=("Siemon",),
        default_gaps=("Patch panels and LightHouse/RIC fiber enclosures require mm dimension verification.",),
    ),
    VendorSpec(
        slug="leviton",
        name="Leviton",
        group="power_rack_passive",
        dtl_dirs=("Leviton",),
        default_gaps=("Opt-X UHDX/SDX fiber enclosures and QuickPort panels require dimension verification.",),
    ),
    VendorSpec(
        slug="belden",
        name="Belden",
        group="power_rack_passive",
        dtl_dirs=("Belden",),
        default_gaps=("FX UHD/ECX fiber enclosures and racks require expansion.",),
    ),
    VendorSpec(
        slug="legrand-chatsworth-conteg",
        name="Legrand / Chatsworth / Conteg",
        group="power_rack_passive",
        dtl_dirs=("Legrand", "Chatsworth-Products", "Conteg"),
        aliases=("Legrand", "Chatsworth Products", "CPI", "Conteg"),
        default_gaps=("CPI GlobalFrame/ZetaFrame and Legrand Nexpand cabinets require expansion.",),
    ),
    # --- Generic / Standards-based NetBox types ---
    VendorSpec(
        slug="generic",
        name="Generic",
        group="generic",
        dtl_dirs=("Generic",),
        aliases=("Standards", "Generic Module Bay Types"),
        default_gaps=("Generic blanking panels, shelves, and 138 standard module-bay-types from devicetype-library.",),
    ),
)
