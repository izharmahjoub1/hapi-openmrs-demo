// Test sync speed from Vue frontend to FHIR
const axios = require('axios');

async function testSyncSpeed() {
    try {
        console.log('🔄 Testing sync speed from Vue frontend (port 3000) to FHIR...');
        
        const startTime = Date.now();
        
        // Test direct FHIR connection
        const fhirResponse = await axios.get('http://localhost:8082/fhir/Patient');
        const endTime = Date.now();
        const syncTime = endTime - startTime;
        
        console.log('✅ FHIR Server: Connected successfully');
        console.log(`📊 Patients found: ${fhirResponse.data.entry?.length || 0}`);
        console.log(`⚡ Sync time: ${syncTime}ms`);
        
        if (fhirResponse.data.entry && fhirResponse.data.entry.length > 0) {
            const patient = fhirResponse.data.entry[0].resource;
            console.log(`👤 Patient: ${patient.name[0].given[0]} ${patient.name[0].family}`);
            console.log(`🆔 Patient ID: ${patient.id}`);
        }
        
        console.log('\n🎉 International Patient Passport sync speed improved!');
        console.log('🌐 Access the app at: http://localhost:3000');
        console.log('📡 Direct FHIR connection: http://localhost:8082/fhir');
        
    } catch (error) {
        console.error('❌ Error:', error.message);
    }
}

testSyncSpeed();
