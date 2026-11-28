
az deployment group create \
  --resource-group RG-WebApp3AzureAppService \
  --template-file AzureTableStorage.bicep \
  --parameters storageAccountName=<tuaccountstorage123> tableName=PageVisits
