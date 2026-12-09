import 'package:flutter/material.dart';

class AchievementsCard extends StatefulWidget {
  final String imagePath;
  const AchievementsCard({super.key, required this.imagePath});

  @override
  State<AchievementsCard> createState() => _AchievementsCardState();
}

class _AchievementsCardState extends State<AchievementsCard> {
  @override
  Widget build(BuildContext context) {
    return Container(
      width: 190,
      height: 350,
      decoration: BoxDecoration(
        color: Color.fromARGB(255, 70, 50, 131),
        borderRadius: BorderRadius.circular(30.0), // Set circular border
      ),
      child: ClipRRect( // Clip content within the rounded container
        borderRadius: BorderRadius.circular(30.0),
        child: Column(
          children: [
            Image.asset(
              widget.imagePath,
              width: 190,
              height: 180,
              fit: BoxFit.fill, // Cover the container area
            ),
             Text("Achievement 1",style: TextStyle(color:Theme.of(context).colorScheme.surface ),),
          ],
        ),
      ),
    );
  }
}
