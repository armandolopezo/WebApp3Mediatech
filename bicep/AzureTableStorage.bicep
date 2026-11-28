
@description('Nombre base para la cuenta de almacenamiento (solo minúsculas y números, 3-24 caracteres).')
param storageAccountName string = 'webapp3mediatech'

@description('Ubicación del recurso en Azure.')
param location string = resourceGroup().location

@description('Nombre de la tabla para almacenar los eventos de visita.')
param tableName string = 'PageVisits'

resource storageAccount 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageAccountName
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
    allowBlobPublicAccess: false
  }
}

resource tableService 'Microsoft.Storage/storageAccounts/tableServices@2023-05-01' = {
  parent: storageAccount
  name: 'default'
}

resource visitsTable 'Microsoft.Storage/storageAccounts/tableServices/tables@2023-05-01' = {
  parent: tableService
  name: tableName
}

output storageAccountName string = storageAccount.name
output tableName string = visitsTable.name
output connectionString string = 'DefaultEndpointsProtocol=https;AccountName=${storageAccount.name};EndpointSuffix=${environment().suffixes.storage};AccountKey=${storageAccount.listKeys().keys[0].value}'

