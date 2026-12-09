import 'package:cloud_firestore/cloud_firestore.dart';

class AchievementsService {
  final FirebaseFirestore firestore = FirebaseFirestore.instance;

  Future<void> createInitialAchievements(String userId) async {
    // Create a subcollection reference for achievements
    CollectionReference achievementsCollection = firestore.collection('users').doc(userId).collection('achievements');

    // Add some initial achievements (replace with your actual data)
    await achievementsCollection.add({
      'name': 'First Achievement',
      'description': 'Completed the tutorial',
      'status' : 'locked'
    });
     await achievementsCollection.add({
      'name': 'on a streak',
      'description': 'solved quizzes for 3 consecutive days',
      'status' : 'locked'
    });

    await achievementsCollection.add({
      'name': 'level up',
      'description': 'reached level 1',
      'status' : 'locked'
    });
     await achievementsCollection.add({
      'name': 'level up',
      'description': 'reached level 2',
      'status' : 'locked'
    });
     await achievementsCollection.add({
      'name': 'level up',
      'description': 'reached level 3',
      'status' : 'locked'
    });
     await achievementsCollection.add({
      'name': 'level up',
      'description': 'reached level 4',
      'status' : 'locked'
    });
    
    
  }
}
