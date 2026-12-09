import 'package:flutter/material.dart';

class CustomTextField extends StatelessWidget {
  const CustomTextField({
    Key? key,
    required this.hint,
    required this.label,
    this.controller,
    this.isPassword = false,
    required this.icon,
  }) : super(key: key);

  final IconData? icon;
  final String hint;
  final String label;
  final bool isPassword;
  final TextEditingController? controller;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 360,
      height: 60,
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(40),
      ),
      child: TextField(
        style: TextStyle(color: Colors.black),
        obscureText: isPassword, // Toggle obscuring for password fields
        controller: controller,
        decoration: InputDecoration(
          prefixIcon: icon != null ? Icon(icon!) : null,
          prefixIconColor: Colors.black,
          hintText: hint,
          labelText: label,
          labelStyle: TextStyle(color: Colors.black),
          enabledBorder: OutlineInputBorder(
            borderSide: BorderSide(color: Colors.black),
            borderRadius: BorderRadius.circular(40),
          ),
          focusedBorder: OutlineInputBorder(
            borderSide: BorderSide(color: Colors.black),
            borderRadius: BorderRadius.circular(40),
          ),
        ),
      ),
    );
  }
}
