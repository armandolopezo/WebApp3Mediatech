
az deployment group create \
  --resource-group <TU-RESOURCE-GROUP> \
  --template-file AzureTableStorage.bicep \
  --parameters storageAccountName=<tuaccountstorage123> tableName=PageVisits
