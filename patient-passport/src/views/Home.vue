<template>
  <div class="home">
    <div class="jumbotron">
      <h1 class="display-4">Patient Passport System</h1>
      <p class="lead">Secure health certificate verification and patient data management</p>
    </div>
    
    <div class="row">
      <div class="col-md-6">
        <div class="card">
          <div class="card-header">
            <h5>Health Certificates</h5>
          </div>
          <div class="card-body">
            <p>View and manage patient health certificates</p>
            <button class="btn btn-primary">View Certificates</button>
          </div>
        </div>
      </div>
      
      <div class="col-md-6">
        <div class="card">
          <div class="card-header">
            <h5>Patient Data</h5>
          </div>
          <div class="card-body">
            <p>Access patient health records and information</p>
            <button class="btn btn-primary">View Records</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Home'
}
</script>

<style scoped>
.jumbotron {
  background-color: #f8f9fa;
  padding: 2rem;
  border-radius: 0.5rem;
  margin-bottom: 2rem;
}
</style>


