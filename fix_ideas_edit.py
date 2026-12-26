import re
with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'r') as f:
    text = f.read()

start = text.find('if (showAddGalleryDialog) {')
end = text.find('// View Mode Dialog for Inspiration Destination')
text = text[:start] + '''if (showAddGalleryDialog) {
        val existingTags = allGalleryTags
        AlertDialog(
            onDismissRequest = { 
                showAddGalleryDialog = false 
                editingGalleryItem = null
            },
            title = { Text(if (editingGalleryItem != null) "Edit Inspiration Image" else "Add Inspiration Image", fontWeight = FontWeight.Bold) },
            text = {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    if (newGalleryPhotoUri != null) {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(160.dp)
                                .clip(RoundedCornerShape(8.dp))
                        ) {
                            CraftPhotoThumbnail(photoUri = newGalleryPhotoUri, modifier = Modifier.fillMaxSize())
                        }
                    }

                    OutlinedTextField(
                        value = newGallerySourceUrl,
                        onValueChange = { newGallerySourceUrl = it },
                        label = { Text("Source URL (Optional)") },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth()
                    )

                    OutlinedTextField(
                        value = newGalleryNotes,
                        onValueChange = { newGalleryNotes = it },
                        label = { Text("Notes / Description (Optional)") },
                        modifier = Modifier.fillMaxWidth()
                    )

                    Text("Tags", style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.SemiBold)
                    if (existingTags.isNotEmpty()) {
                        @OptIn(ExperimentalLayoutApi::class)
                        FlowRow(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(6.dp)
                        ) {
                            existingTags.forEach { tag ->
                                val isSelected = newGallerySelectedTags.contains(tag)
                                FilterChip(
                                    selected = isSelected,
                                    onClick = {
                                        newGallerySelectedTags = if (isSelected) newGallerySelectedTags - tag else newGallerySelectedTags + tag
                                    },
                                    label = { Text(tag) }
                                )
                            }
                        }
                    }

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        OutlinedTextField(
                            value = newGalleryNewTagInput,
                            onValueChange = { newGalleryNewTagInput = it },
                            label = { Text("New Tag") },
                            singleLine = true,
                            modifier = Modifier.weight(1f)
                        )
                        Button(
                            onClick = {
                                if (newGalleryNewTagInput.isNotBlank()) {
                                    val t = newGalleryNewTagInput.trim()
                                    newGallerySelectedTags = newGallerySelectedTags + t
                                    newGalleryNewTagInput = ""
                                }
                            },
                            enabled = newGalleryNewTagInput.isNotBlank()
                        ) {
                            Text("Add")
                        }
                    }
                }
            },
            confirmButton = {
                Button(
                    onClick = {
                        newGalleryPhotoUri?.let { uri ->
                            if (editingGalleryItem != null) {
                                val updated = editingGalleryItem!!.copy(
                                    photoUri = uri,
                                    sourceUrl = newGallerySourceUrl,
                                    notes = newGalleryNotes,
                                    tags = newGallerySelectedTags.joinToString(",")
                                )
                                viewModel.updateGalleryItem(updated)
                            } else {
                                viewModel.addGalleryItem(
                                    photoUri = uri,
                                    sourceUrl = newGallerySourceUrl,
                                    notes = newGalleryNotes,
                                    tags = newGallerySelectedTags.toList()
                                )
                            }
                        }
                        showAddGalleryDialog = false
                        editingGalleryItem = null
                    },
                    enabled = newGalleryPhotoUri != null
                ) {
                    Text(if (editingGalleryItem != null) "Update" else "Save to Gallery")
                }
            },
            dismissButton = {
                TextButton(onClick = { 
                    showAddGalleryDialog = false 
                    editingGalleryItem = null
                }) {
                    Text("Cancel")
                }
            }
        )
    }

    ''' + text[end:]

with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'w') as f:
    f.write(text)
