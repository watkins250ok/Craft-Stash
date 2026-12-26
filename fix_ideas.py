import re
with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'r') as f:
    text = f.read()

# 1. Add viewingGalleryItem and additionalImagePicker
insert_idx = text.find('var showAddGalleryDialog')
text = text[:insert_idx] + '''var viewingGalleryItem by remember { mutableStateOf<InspirationGalleryItemEntity?>(null) }
    
    val additionalImagePicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.PickMultipleVisualMedia()
    ) { uris ->
        if (uris.isNotEmpty() && viewingGalleryItem != null) {
            coroutineScope.launch {
                val newPaths = uris.mapNotNull { uri -> com.example.data.photo.PhotoManager.savePhotoFromUri(context, uri) }
                if (newPaths.isNotEmpty()) {
                    val item = viewingGalleryItem!!
                    val additionalPhotos = try {
                        val array = org.json.JSONArray(item.additionalPhotosJson.ifBlank { "[]" })
                        List(array.length()) { array.getString(it) }
                    } catch (e: Exception) {
                        emptyList<String>()
                    }
                    val newPhotos = additionalPhotos + newPaths
                    val newJson = org.json.JSONArray(newPhotos).toString()
                    val updated = item.copy(additionalPhotosJson = newJson)
                    viewModel.updateGalleryItem(updated)
                    viewingGalleryItem = updated
                }
            }
        }
    }
    
    ''' + text[insert_idx:]

# 2. Add viewingGalleryItem dialog before Add Gallery Dialog
insert_idx = text.find('// Add / Edit Gallery Item Dialog')
if insert_idx == -1: insert_idx = text.find('// View Mode Dialog for Inspiration Destination')
if insert_idx == -1: insert_idx = text.find('// Destination Editor Dialog')
if insert_idx == -1: insert_idx = text.find('if (showAddGalleryDialog)')

text = text[:insert_idx] + '''if (viewingGalleryItem != null) {
        val item = viewingGalleryItem!!
        val additionalPhotos = remember(item.additionalPhotosJson) {
            try {
                val array = org.json.JSONArray(item.additionalPhotosJson.ifBlank { "[]" })
                List(array.length()) { array.getString(it) }
            } catch (e: Exception) {
                emptyList<String>()
            }
        }

        AlertDialog(
            onDismissRequest = { viewingGalleryItem = null },
            title = {
                Text("Inspiration Details", fontWeight = FontWeight.Bold)
            },
            text = {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(200.dp)
                            .androidx.compose.ui.draw.clip(RoundedCornerShape(8.dp))
                    ) {
                        CraftPhotoThumbnail(photoUri = item.photoUri, modifier = Modifier.fillMaxSize())
                    }
                    
                    if (item.notes.isNotBlank()) {
                        Text("Notes: ${item.notes}", style = MaterialTheme.typography.bodyMedium)
                    }

                    if (item.sourceUrl.isNotBlank()) {
                        Text(
                            text = "Source: ${item.sourceUrl}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.clickable {
                                try {
                                    val intent = Intent(Intent.ACTION_VIEW, item.sourceUrl.toUri())
                                    context.startActivity(intent)
                                } catch (_: Exception) {}
                            }
                        )
                    }

                    if (item.tags.isNotBlank()) {
                        @OptIn(ExperimentalLayoutApi::class)
                        FlowRow(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            item.tags.split(",").map { it.trim() }.filter { it.isNotBlank() }.forEach { tag ->
                                CraftTagChip(tag)
                            }
                        }
                    }

                    HorizontalDivider(modifier = Modifier.padding(vertical = 8.dp))

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text("Additional Photos", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                        IconButton(onClick = {
                            additionalImagePicker.launch(
                                PickVisualMediaRequest(ActivityResultContracts.PickMultipleVisualMedia())
                            )
                        }) {
                            Icon(Icons.Default.AddAPhoto, contentDescription = "Add Photos")
                        }
                    }

                    if (additionalPhotos.isNotEmpty()) {
                        LazyRow(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            items(additionalPhotos) { photoUri ->
                                Box(
                                    modifier = Modifier
                                        .size(100.dp)
                                        .androidx.compose.ui.draw.clip(RoundedCornerShape(8.dp))
                                ) {
                                    CraftPhotoThumbnail(photoUri = photoUri, modifier = Modifier.fillMaxSize())
                                    IconButton(
                                        onClick = {
                                            val newPhotos = additionalPhotos - photoUri
                                            val newJson = org.json.JSONArray(newPhotos).toString()
                                            val updated = item.copy(additionalPhotosJson = newJson)
                                            viewModel.updateGalleryItem(updated)
                                            viewingGalleryItem = updated
                                        },
                                        modifier = Modifier
                                            .align(Alignment.TopEnd)
                                            .padding(4.dp)
                                            .size(24.dp)
                                            .background(Color.Black.copy(alpha = 0.5f), CircleShape)
                                    ) {
                                        Icon(Icons.Default.Close, contentDescription = "Remove photo", tint = Color.White, modifier = Modifier.size(12.dp))
                                    }
                                }
                            }
                        }
                    }

                    Spacer(modifier = Modifier.height(8.dp))
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceEvenly
                    ) {
                        IconButton(
                            onClick = {
                                viewingGalleryItem = null
                                editingGalleryItem = item
                                newGalleryPhotoUri = item.photoUri
                                newGallerySourceUrl = item.sourceUrl
                                newGalleryNotes = item.notes
                                newGallerySelectedTags = item.tags.split(",").map { it.trim() }.filter { it.isNotBlank() }.toSet()
                                newGalleryNewTagInput = ""
                                showAddGalleryDialog = true
                            }
                        ) {
                            Icon(Icons.Default.Edit, contentDescription = "Edit")
                        }

                        IconButton(
                            onClick = {
                                viewModel.deleteGalleryItem(item)
                                viewingGalleryItem = null
                            }
                        ) {
                            Icon(Icons.Default.Delete, contentDescription = "Delete", tint = MaterialTheme.colorScheme.error)
                        }
                        
                        Button(
                            onClick = {
                                viewingGalleryItem = null
                                viewModel.prepareProjectFromGallery(item)
                                onNavigateToAddProject()
                            }
                        ) {
                            Icon(Icons.Default.DesignServices, null, modifier = Modifier.size(16.dp))
                            Spacer(modifier = Modifier.width(4.dp))
                            Text("To Project")
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { viewingGalleryItem = null }) {
                    Text("Close")
                }
            }
        )
    }

    ''' + text[insert_idx:]

with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'w') as f:
    f.write(text)
