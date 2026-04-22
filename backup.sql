-- MySQL dump 10.13  Distrib 8.0.44, for Win64 (x86_64)
--
-- Host: localhost    Database: sistema_herramientas
-- ------------------------------------------------------
-- Server version	8.0.44

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `alumnos`
--

DROP TABLE IF EXISTS `alumnos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `alumnos` (
  `id_alumno` int NOT NULL AUTO_INCREMENT,
  `matricula` varchar(20) NOT NULL,
  `nombre_completo` varchar(200) NOT NULL,
  `correo` varchar(150) NOT NULL,
  `carrera` varchar(100) DEFAULT NULL,
  `contrasena_hash` varchar(255) NOT NULL,
  `fecha_registro` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_alumno`),
  UNIQUE KEY `matricula` (`matricula`),
  UNIQUE KEY `correo` (`correo`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `alumnos`
--

LOCK TABLES `alumnos` WRITE;
/*!40000 ALTER TABLE `alumnos` DISABLE KEYS */;
INSERT INTO `alumnos` VALUES (1,'1224100614','Claudia Lizbeth Méndez Galván','1224100614.clmg@gmail.com','mecatronica','scrypt:32768:8:1$MvQZiUvX4ohDHu16$b8634b2e2472c044a02f09f1f7f34ceb2c1e2b155e0975e4b4faee31ba06734d11d59d5209c19bc7c41cd5a37b730acb6cc647b95021e4232168809f0f56ed7f','2026-02-25 20:48:45'),(2,'1224100123','Cristian Efraín Oropeza Yepiz','1224100123@gmail.com','energias Renovables','scrypt:32768:8:1$HLfTOoxrBW0i2Qrm$0adb8b58a736580c1a85b33e2dd7c0812c4ea64f71860510d55f058a0c11b82a71949f4581d72c94bc9fc8053c6523851b03ba5c93d8c1b58fa6e12ff1d2ec7f','2026-02-27 21:11:12');
/*!40000 ALTER TABLE `alumnos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `danos`
--

DROP TABLE IF EXISTS `danos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `danos` (
  `id_dano` int NOT NULL AUTO_INCREMENT,
  `id_prestamo` int NOT NULL,
  `alumno_matricula` varchar(20) NOT NULL,
  `descripcion` text NOT NULL,
  `costo` decimal(10,2) NOT NULL,
  `estado_pago` enum('Pendiente','Pagado') DEFAULT 'Pendiente',
  `fecha_registro` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_dano`),
  KEY `id_prestamo` (`id_prestamo`),
  KEY `alumno_matricula` (`alumno_matricula`),
  CONSTRAINT `danos_ibfk_1` FOREIGN KEY (`id_prestamo`) REFERENCES `prestamos` (`id_prestamo`),
  CONSTRAINT `danos_ibfk_2` FOREIGN KEY (`alumno_matricula`) REFERENCES `alumnos` (`matricula`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `danos`
--

LOCK TABLES `danos` WRITE;
/*!40000 ALTER TABLE `danos` DISABLE KEYS */;
INSERT INTO `danos` VALUES (1,1,'1224100123','Daño a mi corazón',2000.00,'Pendiente','2026-04-12 22:55:37'),(2,2,'1224100614','destornillador roto',100.00,'Pendiente','2026-04-12 23:17:16'),(3,10,'1224100123','Pantalla dañada',500.00,'Pendiente','2026-04-15 21:01:39'),(4,11,'1224100614','Rota',100.00,'Pagado','2026-04-16 09:13:19');
/*!40000 ALTER TABLE `danos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `herramientas`
--

DROP TABLE IF EXISTS `herramientas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `herramientas` (
  `id_herramienta` int NOT NULL AUTO_INCREMENT,
  `codigo_inventario` varchar(50) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `descripcion` text,
  `categoria` varchar(100) DEFAULT NULL,
  `cantidad_total` int NOT NULL DEFAULT '0',
  `cantidad_disponible` int NOT NULL DEFAULT '0',
  `fecha_registro` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_herramienta`),
  UNIQUE KEY `codigo_inventario` (`codigo_inventario`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `herramientas`
--

LOCK TABLES `herramientas` WRITE;
/*!40000 ALTER TABLE `herramientas` DISABLE KEYS */;
INSERT INTO `herramientas` VALUES (1,'MAR-01','Martillo','Martillo trupper rojo','Herramienta Manual',200,117,'2026-02-27 00:02:34'),(2,'MULT-02','Multímetro digital','Multimetro Fluke ','Alimentación',400,201,'2026-02-27 00:05:35'),(5,'PINZ-03','Pinzas','Pinzas de corte','Medición',50,47,'2026-03-01 20:20:27'),(6,'prueba','prueba','ppppa','',15,8,'2026-03-05 09:29:16'),(7,'CAU-04','Cautin','cautin rojo','Alimentación',36,36,'2026-03-08 22:07:39'),(8,'MULT-001','Multimetro Digital','Multimetro con pantalla LCD','Medicion',10,10,'2026-03-08 22:12:14'),(9,'SOLD-001','Soldador de Estano','Soldador 40W con punta fina','Soldadura',5,5,'2026-03-08 22:12:14'),(14,'DES-005','Destornillador','precisión','Herramienta manual',10,6,'2026-03-09 09:37:00'),(18,'PROT-10','Protoboard','Placa electronica','Medicion',8,7,'2026-03-09 09:39:03'),(19,'PIL-09','Bateria','Bateria AAA','',12,7,'2026-03-09 09:39:03'),(25,'P088','Estaño','','Soldadura',2,2,'2026-04-17 11:55:32');
/*!40000 ALTER TABLE `herramientas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `laboratoristas`
--

DROP TABLE IF EXISTS `laboratoristas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `laboratoristas` (
  `id_laboratorista` int NOT NULL AUTO_INCREMENT,
  `nombre_completo` varchar(200) NOT NULL,
  `usuario` varchar(50) NOT NULL,
  `contrasena_hash` varchar(255) NOT NULL,
  PRIMARY KEY (`id_laboratorista`),
  UNIQUE KEY `usuario` (`usuario`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `laboratoristas`
--

LOCK TABLES `laboratoristas` WRITE;
/*!40000 ALTER TABLE `laboratoristas` DISABLE KEYS */;
INSERT INTO `laboratoristas` VALUES (1,'Laboratorista Principal','laboratorista','scrypt:32768:8:1$SHsyOJFFUk3BcBNg$418f534a84f9c21766a763e00e157d2fa8d123f8677ffc3dc1445e397245c567e80e90dc8f62c07d5a503a98ca1c49a570113db8fe4ad11d869a446cbcf8e222');
/*!40000 ALTER TABLE `laboratoristas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pagos_paypal`
--

DROP TABLE IF EXISTS `pagos_paypal`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pagos_paypal` (
  `id_pago` int NOT NULL AUTO_INCREMENT,
  `id_dano` int NOT NULL,
  `alumno_matricula` varchar(20) NOT NULL,
  `id_transaccion_paypal` varchar(100) DEFAULT NULL,
  `monto` decimal(10,2) DEFAULT NULL,
  `estado` enum('Pendiente','Completado','Cancelado') DEFAULT 'Pendiente',
  `fecha_pago` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_pago`),
  KEY `id_dano` (`id_dano`),
  KEY `alumno_matricula` (`alumno_matricula`),
  CONSTRAINT `pagos_paypal_ibfk_1` FOREIGN KEY (`id_dano`) REFERENCES `danos` (`id_dano`),
  CONSTRAINT `pagos_paypal_ibfk_2` FOREIGN KEY (`alumno_matricula`) REFERENCES `alumnos` (`matricula`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pagos_paypal`
--

LOCK TABLES `pagos_paypal` WRITE;
/*!40000 ALTER TABLE `pagos_paypal` DISABLE KEYS */;
/*!40000 ALTER TABLE `pagos_paypal` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `piezas_herramienta`
--

DROP TABLE IF EXISTS `piezas_herramienta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `piezas_herramienta` (
  `id_pieza` int NOT NULL AUTO_INCREMENT,
  `id_herramienta` int NOT NULL,
  `numero_serie` varchar(50) DEFAULT NULL,
  `estado` enum('disponible','prestada','baja') DEFAULT 'disponible',
  `motivo_baja` varchar(255) DEFAULT NULL,
  `fecha_baja` datetime DEFAULT NULL,
  PRIMARY KEY (`id_pieza`),
  UNIQUE KEY `numero_serie` (`numero_serie`),
  KEY `id_herramienta` (`id_herramienta`),
  CONSTRAINT `piezas_herramienta_ibfk_1` FOREIGN KEY (`id_herramienta`) REFERENCES `herramientas` (`id_herramienta`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `piezas_herramienta`
--

LOCK TABLES `piezas_herramienta` WRITE;
/*!40000 ALTER TABLE `piezas_herramienta` DISABLE KEYS */;
INSERT INTO `piezas_herramienta` VALUES (1,25,'P088-001','disponible',NULL,NULL),(2,25,'P088-002','disponible',NULL,NULL);
/*!40000 ALTER TABLE `piezas_herramienta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `prestamos`
--

DROP TABLE IF EXISTS `prestamos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `prestamos` (
  `id_prestamo` int NOT NULL AUTO_INCREMENT,
  `id_solicitud` int NOT NULL,
  `alumno_matricula` varchar(20) NOT NULL,
  `id_herramienta` int NOT NULL,
  `cantidad` int NOT NULL,
  `fecha_entrega` datetime DEFAULT CURRENT_TIMESTAMP,
  `fecha_devolucion` datetime DEFAULT NULL,
  `estado` enum('Activo','Devuelto','Con daño') DEFAULT 'Activo',
  PRIMARY KEY (`id_prestamo`),
  KEY `id_solicitud` (`id_solicitud`),
  KEY `alumno_matricula` (`alumno_matricula`),
  KEY `id_herramienta` (`id_herramienta`),
  CONSTRAINT `prestamos_ibfk_1` FOREIGN KEY (`id_solicitud`) REFERENCES `solicitudes` (`id_solicitud`),
  CONSTRAINT `prestamos_ibfk_2` FOREIGN KEY (`alumno_matricula`) REFERENCES `alumnos` (`matricula`),
  CONSTRAINT `prestamos_ibfk_3` FOREIGN KEY (`id_herramienta`) REFERENCES `herramientas` (`id_herramienta`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `prestamos`
--

LOCK TABLES `prestamos` WRITE;
/*!40000 ALTER TABLE `prestamos` DISABLE KEYS */;
INSERT INTO `prestamos` VALUES (1,3,'1224100123',2,3,'2026-04-11 23:53:09','2026-04-12 22:55:37','Con daño'),(2,9,'1224100614',14,3,'2026-04-11 23:59:53','2026-04-12 23:17:16','Con daño'),(3,9,'1224100614',6,1,'2026-04-11 23:59:53','2026-04-12 23:40:28','Devuelto'),(4,1,'1224100614',2,1,'2026-04-12 22:54:35','2026-04-12 22:54:59','Devuelto'),(5,4,'1224100123',1,1,'2026-04-12 22:59:39','2026-04-13 00:13:39','Devuelto'),(6,6,'1224100123',1,4,'2026-04-12 23:16:01','2026-04-12 23:42:11','Devuelto'),(7,10,'1224100614',19,3,'2026-04-15 20:13:30',NULL,'Activo'),(8,10,'1224100614',18,1,'2026-04-15 20:13:30',NULL,'Activo'),(9,5,'1224100123',1,1,'2026-04-15 21:01:01','2026-04-15 21:01:21','Devuelto'),(10,5,'1224100123',2,6,'2026-04-15 21:01:01','2026-04-15 21:01:39','Con daño'),(11,11,'1224100614',18,1,'2026-04-16 09:04:30','2026-04-16 09:13:19','Con daño'),(12,11,'1224100614',19,2,'2026-04-16 09:04:30',NULL,'Activo');
/*!40000 ALTER TABLE `prestamos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `solicitud_detalle`
--

DROP TABLE IF EXISTS `solicitud_detalle`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `solicitud_detalle` (
  `id_detalle` int NOT NULL AUTO_INCREMENT,
  `id_solicitud` int NOT NULL,
  `id_herramienta` int NOT NULL,
  `cantidad` int NOT NULL,
  `fecha_entrega` datetime DEFAULT NULL,
  `fecha_devolucion` datetime DEFAULT NULL,
  PRIMARY KEY (`id_detalle`),
  KEY `id_solicitud` (`id_solicitud`),
  KEY `id_herramienta` (`id_herramienta`),
  CONSTRAINT `solicitud_detalle_ibfk_1` FOREIGN KEY (`id_solicitud`) REFERENCES `solicitudes` (`id_solicitud`) ON DELETE CASCADE,
  CONSTRAINT `solicitud_detalle_ibfk_2` FOREIGN KEY (`id_herramienta`) REFERENCES `herramientas` (`id_herramienta`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `solicitud_detalle`
--

LOCK TABLES `solicitud_detalle` WRITE;
/*!40000 ALTER TABLE `solicitud_detalle` DISABLE KEYS */;
INSERT INTO `solicitud_detalle` VALUES (1,1,2,1,'2026-04-12 22:54:36',NULL),(2,2,1,15,NULL,NULL),(3,3,2,3,'2026-04-11 23:53:09',NULL),(4,4,1,1,'2026-04-12 22:59:40',NULL),(5,5,1,1,'2026-04-15 21:01:01',NULL),(6,5,2,6,'2026-04-15 21:01:01',NULL),(7,6,1,4,'2026-04-12 23:16:01',NULL),(8,7,1,3,NULL,NULL),(9,7,2,5,NULL,NULL),(10,7,5,3,NULL,NULL),(11,7,6,6,NULL,NULL),(12,8,19,5,NULL,NULL),(13,8,1,3,NULL,NULL),(14,9,14,3,'2026-04-11 23:59:54',NULL),(15,9,6,1,'2026-04-11 23:59:54',NULL),(16,10,19,3,'2026-04-15 20:13:30',NULL),(17,10,18,1,'2026-04-15 20:13:30',NULL),(18,11,18,1,'2026-04-16 09:04:30',NULL),(19,11,19,2,'2026-04-16 09:04:30',NULL),(20,12,14,1,NULL,NULL);
/*!40000 ALTER TABLE `solicitud_detalle` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `solicitudes`
--

DROP TABLE IF EXISTS `solicitudes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `solicitudes` (
  `id_solicitud` int NOT NULL AUTO_INCREMENT,
  `alumno_matricula` varchar(20) NOT NULL,
  `grupo` varchar(10) NOT NULL,
  `fecha_solicitud` datetime NOT NULL,
  `estado` enum('Pendiente','Aprobada','Rechazada','Entregada','Devuelta') DEFAULT 'Pendiente',
  `laboratorista_usuario` varchar(50) DEFAULT NULL,
  `fecha_validacion` datetime DEFAULT NULL,
  `comentarios` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_solicitud`),
  KEY `alumno_matricula` (`alumno_matricula`),
  CONSTRAINT `solicitudes_ibfk_1` FOREIGN KEY (`alumno_matricula`) REFERENCES `alumnos` (`matricula`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `solicitudes`
--

LOCK TABLES `solicitudes` WRITE;
/*!40000 ALTER TABLE `solicitudes` DISABLE KEYS */;
INSERT INTO `solicitudes` VALUES (1,'1224100614','GTID151','2026-03-02 00:00:00','Entregada','laboratorista','2026-03-05 09:49:27','','2026-03-02 01:13:30'),(2,'1224100123','GTID152','2026-03-02 00:00:00','Rechazada','laboratorista','2026-03-08 22:14:07','','2026-03-02 01:19:39'),(3,'1224100123','GTID152','2026-03-02 00:00:00','Entregada','laboratorista','2026-03-09 09:40:04','','2026-03-02 01:52:34'),(4,'1224100123','GTID152','2026-03-02 00:00:00','Entregada','laboratorista','2026-04-12 22:57:38','','2026-03-02 01:53:34'),(5,'1224100123','GTID152','2026-03-02 00:00:00','Entregada','laboratorista','2026-04-13 00:12:56','','2026-03-02 01:56:08'),(6,'1224100123','GTID152','2026-03-02 00:00:00','Entregada','laboratorista','2026-04-12 23:15:45','','2026-03-02 02:02:18'),(7,'1224100614','GTID151','2026-03-05 00:00:00','Pendiente',NULL,NULL,NULL,'2026-03-05 15:48:46'),(8,'1224100614','GTID151','2026-03-09 00:00:00','Rechazada','laboratorista','2026-04-12 23:03:52','','2026-03-09 15:41:08'),(9,'1224100614','GTID151','2026-04-12 00:00:00','Entregada','laboratorista','2026-04-11 23:59:43','','2026-04-12 05:58:54'),(10,'1224100614','GTID151','2026-04-16 00:00:00','Entregada','laboratorista','2026-04-15 20:13:14','','2026-04-16 02:09:37'),(11,'1224100614','GTID151','2026-04-16 00:00:00','Entregada','laboratorista','2026-04-16 09:04:07','','2026-04-16 14:58:36'),(12,'1224100614','GTID151','2026-04-17 08:40:12','Pendiente',NULL,NULL,NULL,'2026-04-17 14:40:11');
/*!40000 ALTER TABLE `solicitudes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ventas`
--

DROP TABLE IF EXISTS `ventas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ventas` (
  `id` int NOT NULL AUTO_INCREMENT,
  `fecha` date NOT NULL,
  `monto` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ventas`
--

LOCK TABLES `ventas` WRITE;
/*!40000 ALTER TABLE `ventas` DISABLE KEYS */;
INSERT INTO `ventas` VALUES (1,'2025-01-15',500.00),(2,'2025-02-20',1200.00),(3,'2025-03-10',800.00);
/*!40000 ALTER TABLE `ventas` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-04-17 14:36:14
