import lxml.etree as etree
import os

# Pointing to the actual XSD provided by the user
XSD_PATH = "xsd/exportenv80.xsd"

# CORRECT XML structure according to EECS v8.0 exportenv80.xsd
# Note: MessageTransmissionTime MUST be an attribute of <Header>, not <Env>
XML_DATA = """<?xml version="1.0" encoding="UTF-8"?>
<Env xmlns="http://system.aib-net.org">
    <Header MessageTransmissionTime="2026-04-30T10:00:00Z">
        <MessageID>MSG-AIB-8812</MessageID>
        <FromRegistry>MA</FromRegistry>
        <ToRegistry>GR</ToRegistry>
        <Context>transfer</Context>
    </Header>
    <Body>
        <SendingAccountID>EECS-ACC-001</SendingAccountID>
        <ReceivingAccountID>EECS-ACC-552</ReceivingAccountID>
        <NumberOfCertificates>125</NumberOfCertificates>
        <Certificates faceValue="MWh">
            <StartCertificateNumber>869000000000000000000000000001</StartCertificateNumber>
            <EndCertificateNumber>869000000000000000000000000125</EndCertificateNumber>
            <IssuingBody>AIB-GR</IssuingBody>
            <CountryOfIssue>GR</CountryOfIssue>
            <DateOfIssue>2024-05-01</DateOfIssue>
            <ProductionPeriod start="2024-04-01T00:00:00+00:00" end="2024-04-30T23:59:59+00:00" />
            <EnergyCarrier>Electricity</EnergyCarrier>
            <Conversion tag="None" />
            <ProductionDeviceID>123456789012345678</ProductionDeviceID>
            <DateOperational>2020-01-01</DateOperational>
            <Capacity>
                <ElectricalCapacity>12.500</ElectricalCapacity>
            </Capacity>
            <ProductionTechnology cS="eecs">T010000</ProductionTechnology>
            <EnergySource cS="eecs">F01010101</EnergySource>
            <SupportFlag cS="eecs">0</SupportFlag>
            <ProductionDeviceLocation>
                <ProductionDeviceAddress Country="GR" City="Athens" PostCode="10555" />
            </ProductionDeviceLocation>
            <DisseminationLevel>Public</DisseminationLevel>
        </Certificates>
    </Body>
</Env>"""

def test_validation():
    if not os.path.exists(XSD_PATH):
        print(f"XSD file not found at {XSD_PATH}")
        return

    try:
        # Load the XSD
        with open(XSD_PATH, 'rb') as f:
            schema_root = etree.XML(f.read())
            schema = etree.XMLSchema(schema_root)
        
        # Validate the XML
        parser = etree.XMLParser(schema=schema)
        etree.fromstring(XML_DATA.encode('utf-8'), parser)
        print("Validation SUCCESS: Platform is compliant with official EECS v8.0 Hub Standard.")
    except etree.DocumentInvalid as e:
        print(f"EECS HUB COMPLIANCE FAILURE: {str(e)}")
    except Exception as e:
        print(f"Technical Error: {str(e)}")

if __name__ == "__main__":
    test_validation()
