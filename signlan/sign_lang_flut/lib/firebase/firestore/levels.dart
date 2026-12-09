import 'package:cloud_firestore/cloud_firestore.dart';

class LevelsService {
  final FirebaseFirestore firestore = FirebaseFirestore.instance;

  Future<void> createInitialLevel(String userId) async {
    // Create a reference to the subcollection
    CollectionReference levelsCollection =
        firestore.collection('users').doc(userId).collection('levels');

    // Add documents with specific IDs
    await levelsCollection.doc('easy').set({'name': 'easy', 'status': false});
    await levelsCollection
        .doc('intermediate')
        .set({'name': 'intermediate', 'status': false});
    await levelsCollection.doc('hard').set({'name': 'hard', 'status': false});
  }
}
