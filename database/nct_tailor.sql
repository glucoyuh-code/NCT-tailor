-- NCT Tailor: CSDL MySQL kèm dữ liệu mẫu (giả lập). Tạo bởi: python manage.py migrate && python manage.py seed_demo
-- Import: mysql -u root -p < database/nct_tailor.sql   (tự tạo database nct_tailor)
-- Mật khẩu mọi tài khoản test: demo12345. SĐT và số đo được mã hóa AES-256-GCM: để trống FIELD_ENCRYPTION_KEY trong .env để đọc được.


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `nct_tailor` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */;

USE `nct_tailor`;
DROP TABLE IF EXISTS `accounts_customeraccount`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `accounts_customeraccount` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `phone` longtext NOT NULL,
  `address` varchar(255) NOT NULL,
  `must_change_password` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `user_id` int(11) NOT NULL,
  `phone_index` varchar(64) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  UNIQUE KEY `accounts_customeraccount_phone_index_97ee9eb5_uniq` (`phone_index`),
  KEY `accounts_customeraccount_phone_index_97ee9eb5` (`phone_index`),
  CONSTRAINT `accounts_customeraccount_user_id_e6989d92_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `accounts_customeraccount` WRITE;
/*!40000 ALTER TABLE `accounts_customeraccount` DISABLE KEYS */;
INSERT INTO `accounts_customeraccount` VALUES
(1,'aes256gcm$+QjbiFidLzbIDr4zz1XBxSfU5R3CuqOqy3ss1anJGdZHD/sy2Kw=','12 Bạch Đằng, Hải Châu, Đà Nẵng',0,'2026-12-03 15:27:46.397334',4,'503af68ae2ea9c2043cdd7c98ea94a900d94091007b9c40afba283139039059f');
/*!40000 ALTER TABLE `accounts_customeraccount` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `aftercare_alterationticket`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `aftercare_alterationticket` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `garment` varchar(200) NOT NULL,
  `work` longtext NOT NULL,
  `item_count` int(10) unsigned NOT NULL CHECK (`item_count` >= 0),
  `received_date` date NOT NULL,
  `due_date` date DEFAULT NULL,
  `status` varchar(20) NOT NULL,
  `fee_type` varchar(10) NOT NULL,
  `fee_amount` decimal(12,0) NOT NULL,
  `fee_note` varchar(255) NOT NULL,
  `fee_confirmed_by_name` varchar(150) NOT NULL,
  `fee_confirmed_at` datetime(6) DEFAULT NULL,
  `delivered_at` datetime(6) DEFAULT NULL,
  `staff_notes` longtext NOT NULL,
  `created_by_name` varchar(150) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `customer_id` bigint(20) NOT NULL,
  `fee_confirmed_by_id` int(11) DEFAULT NULL,
  `service_request_id` bigint(20) DEFAULT NULL,
  `tailoring_order_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `aftercare_alteration_customer_id_576fc8ff_fk_backoffic` (`customer_id`),
  KEY `aftercare_alteration_fee_confirmed_by_id_b042e31f_fk_auth_user` (`fee_confirmed_by_id`),
  KEY `aftercare_alteration_service_request_id_8c354a8f_fk_backoffic` (`service_request_id`),
  KEY `aftercare_alteration_tailoring_order_id_c523c987_fk_orders_ta` (`tailoring_order_id`),
  CONSTRAINT `aftercare_alteration_customer_id_576fc8ff_fk_backoffic` FOREIGN KEY (`customer_id`) REFERENCES `backoffice_customer` (`id`),
  CONSTRAINT `aftercare_alteration_fee_confirmed_by_id_b042e31f_fk_auth_user` FOREIGN KEY (`fee_confirmed_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `aftercare_alteration_service_request_id_8c354a8f_fk_backoffic` FOREIGN KEY (`service_request_id`) REFERENCES `backoffice_servicerequest` (`id`),
  CONSTRAINT `aftercare_alteration_tailoring_order_id_c523c987_fk_orders_ta` FOREIGN KEY (`tailoring_order_id`) REFERENCES `orders_tailoringorder` (`id`),
  CONSTRAINT `alteration_fee_matches_type` CHECK (`fee_amount` > 0 and `fee_type` = 'paid' or `fee_type` <> 'paid' and `fee_amount` = 0)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `aftercare_alterationticket` WRITE;
/*!40000 ALTER TABLE `aftercare_alterationticket` DISABLE KEYS */;
INSERT INTO `aftercare_alterationticket` VALUES
(1,'Quần âu xanh than','Lên lai 1.5 cm',1,'2026-12-03','2026-12-02','delivered','free',0,'','',NULL,'2026-12-02 08:00:00.000000','','Lê Thu Hà','2026-12-03 15:27:46.424657','2026-12-03 15:27:46.424661',1,NULL,NULL,1),
(2,'Áo vest xám','Bóp eo 1.5 cm',1,'2026-12-03','2026-11-29','delivered','paid',250000,'','',NULL,'2026-11-29 09:00:00.000000','','Lê Thu Hà','2026-12-03 15:27:46.425386','2026-12-03 15:27:46.425390',6,NULL,NULL,NULL),
(3,'Sơ mi trắng','Thu tay áo 1 cm',1,'2026-12-03','2026-12-02','in_progress','pending',0,'','',NULL,NULL,'','Lê Thu Hà','2026-12-03 15:27:46.425883','2026-12-03 15:27:46.425888',3,NULL,NULL,NULL);
/*!40000 ALTER TABLE `aftercare_alterationticket` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
INSERT INTO `auth_group` VALUES
(2,'Nhân viên cửa hàng'),
(3,'Nhân viên kho'),
(1,'Quản lý');
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=101 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES
(1,'Can add log entry',1,'add_logentry'),
(2,'Can change log entry',1,'change_logentry'),
(3,'Can delete log entry',1,'delete_logentry'),
(4,'Can view log entry',1,'view_logentry'),
(5,'Can add permission',3,'add_permission'),
(6,'Can change permission',3,'change_permission'),
(7,'Can delete permission',3,'delete_permission'),
(8,'Can view permission',3,'view_permission'),
(9,'Can add group',2,'add_group'),
(10,'Can change group',2,'change_group'),
(11,'Can delete group',2,'delete_group'),
(12,'Can view group',2,'view_group'),
(13,'Can add user',4,'add_user'),
(14,'Can change user',4,'change_user'),
(15,'Can delete user',4,'delete_user'),
(16,'Can view user',4,'view_user'),
(17,'Can add content type',5,'add_contenttype'),
(18,'Can change content type',5,'change_contenttype'),
(19,'Can delete content type',5,'delete_contenttype'),
(20,'Can view content type',5,'view_contenttype'),
(21,'Can add session',6,'add_session'),
(22,'Can change session',6,'change_session'),
(23,'Can delete session',6,'delete_session'),
(24,'Can view session',6,'view_session'),
(25,'Can add Khách hàng',7,'add_customer'),
(26,'Can change Khách hàng',7,'change_customer'),
(27,'Can delete Khách hàng',7,'delete_customer'),
(28,'Can view Khách hàng',7,'view_customer'),
(29,'Can add Yêu cầu dịch vụ',8,'add_servicerequest'),
(30,'Can change Yêu cầu dịch vụ',8,'change_servicerequest'),
(31,'Can delete Yêu cầu dịch vụ',8,'delete_servicerequest'),
(32,'Can view Yêu cầu dịch vụ',8,'view_servicerequest'),
(33,'Can add Đơn may',9,'add_tailoringorder'),
(34,'Can change Đơn may',9,'change_tailoringorder'),
(35,'Can delete Đơn may',9,'delete_tailoringorder'),
(36,'Can view Đơn may',9,'view_tailoringorder'),
(37,'Can add Chi tiết trang phục',10,'add_tailoringorderitem'),
(38,'Can change Chi tiết trang phục',10,'change_tailoringorderitem'),
(39,'Can delete Chi tiết trang phục',10,'delete_tailoringorderitem'),
(40,'Can view Chi tiết trang phục',10,'view_tailoringorderitem'),
(41,'Can add Vải',11,'add_fabric'),
(42,'Can change Vải',11,'change_fabric'),
(43,'Can delete Vải',11,'delete_fabric'),
(44,'Can view Vải',11,'view_fabric'),
(45,'Can add Giao dịch kho vải',12,'add_stockmovement'),
(46,'Can change Giao dịch kho vải',12,'change_stockmovement'),
(47,'Can delete Giao dịch kho vải',12,'delete_stockmovement'),
(48,'Can view Giao dịch kho vải',12,'view_stockmovement'),
(49,'Can add Danh mục sản phẩm',13,'add_category'),
(50,'Can change Danh mục sản phẩm',13,'change_category'),
(51,'Can delete Danh mục sản phẩm',13,'delete_category'),
(52,'Can view Danh mục sản phẩm',13,'view_category'),
(53,'Can add Sản phẩm',14,'add_product'),
(54,'Can change Sản phẩm',14,'change_product'),
(55,'Can delete Sản phẩm',14,'delete_product'),
(56,'Can view Sản phẩm',14,'view_product'),
(57,'Can add Màu sản phẩm',15,'add_productcolor'),
(58,'Can change Màu sản phẩm',15,'change_productcolor'),
(59,'Can delete Màu sản phẩm',15,'delete_productcolor'),
(60,'Can view Màu sản phẩm',15,'view_productcolor'),
(61,'Can add Ảnh sản phẩm',16,'add_productimage'),
(62,'Can change Ảnh sản phẩm',16,'change_productimage'),
(63,'Can delete Ảnh sản phẩm',16,'delete_productimage'),
(64,'Can view Ảnh sản phẩm',16,'view_productimage'),
(65,'Can add Đơn mua online',17,'add_onlineorder'),
(66,'Can change Đơn mua online',17,'change_onlineorder'),
(67,'Can delete Đơn mua online',17,'delete_onlineorder'),
(68,'Can view Đơn mua online',17,'view_onlineorder'),
(69,'Can add online order event',18,'add_onlineorderevent'),
(70,'Can change online order event',18,'change_onlineorderevent'),
(71,'Can delete online order event',18,'delete_onlineorderevent'),
(72,'Can view online order event',18,'view_onlineorderevent'),
(73,'Can add Sản phẩm trong đơn online',19,'add_onlineorderitem'),
(74,'Can change Sản phẩm trong đơn online',19,'change_onlineorderitem'),
(75,'Can delete Sản phẩm trong đơn online',19,'delete_onlineorderitem'),
(76,'Can view Sản phẩm trong đơn online',19,'view_onlineorderitem'),
(77,'Can add Phiếu chỉnh sửa',20,'add_alterationticket'),
(78,'Can change Phiếu chỉnh sửa',20,'change_alterationticket'),
(79,'Can delete Phiếu chỉnh sửa',20,'delete_alterationticket'),
(80,'Can view Phiếu chỉnh sửa',20,'view_alterationticket'),
(81,'Can add Yêu cầu hỗ trợ',22,'add_supportticket'),
(82,'Can change Yêu cầu hỗ trợ',22,'change_supportticket'),
(83,'Can delete Yêu cầu hỗ trợ',22,'delete_supportticket'),
(84,'Can view Yêu cầu hỗ trợ',22,'view_supportticket'),
(85,'Can add support note',21,'add_supportnote'),
(86,'Can change support note',21,'change_supportnote'),
(87,'Can delete support note',21,'delete_supportnote'),
(88,'Can view support note',21,'view_supportnote'),
(89,'Can add Tài khoản khách hàng',23,'add_customeraccount'),
(90,'Can change Tài khoản khách hàng',23,'change_customeraccount'),
(91,'Can delete Tài khoản khách hàng',23,'delete_customeraccount'),
(92,'Can view Tài khoản khách hàng',23,'view_customeraccount'),
(93,'Can add Lịch hẹn',24,'add_booking'),
(94,'Can change Lịch hẹn',24,'change_booking'),
(95,'Can delete Lịch hẹn',24,'delete_booking'),
(96,'Can view Lịch hẹn',24,'view_booking'),
(97,'Can add Cài đặt cửa hàng',25,'add_sitesettings'),
(98,'Can change Cài đặt cửa hàng',25,'change_sitesettings'),
(99,'Can delete Cài đặt cửa hàng',25,'delete_sitesettings'),
(100,'Can view Cài đặt cửa hàng',25,'view_sitesettings');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;
INSERT INTO `auth_user` VALUES
(1,'bcrypt_sha256$$2b$12$PqMoZfONk4TKhRFA17HfFexjDv5Z/TtDP2tNlXFSEvp4zL509TZXu',NULL,1,'quanly','Trần Minh','Quản lý','',1,1,'2026-12-03 15:27:45.438927'),
(2,'bcrypt_sha256$$2b$12$qzLZFZPUKDKoI5IFpItK4e2VIeI7hTJnmT96kXs5Fz9.xrF6Y2OtK',NULL,0,'nhanvien','Lê Thu','Hà','',1,1,'2026-12-03 15:27:45.672879'),
(3,'bcrypt_sha256$$2b$12$MjGeBJDBCWbpK11VBKgn4.g5ne8BLzeWL4CscW.QaTzqwZr75mApm',NULL,0,'kho','Phạm Văn','Kiên','',1,1,'2026-12-03 15:27:45.916744'),
(4,'bcrypt_sha256$$2b$12$3vyW5XI5KKQjheOuHSIOeeT957NPy5QGCwkdxAU4IVzEzXJTqpVju',NULL,0,'kh0905000001','Văn An','Nguyễn','an.demo@example.com',0,1,'2026-12-03 15:27:46.165534');
/*!40000 ALTER TABLE `auth_user` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_user_groups` WRITE;
/*!40000 ALTER TABLE `auth_user_groups` DISABLE KEYS */;
INSERT INTO `auth_user_groups` VALUES
(1,1,1),
(2,2,2),
(3,3,3);
/*!40000 ALTER TABLE `auth_user_groups` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `auth_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `backoffice_customer`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `backoffice_customer` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `full_name` varchar(150) NOT NULL,
  `phone` longtext NOT NULL,
  `email` varchar(254) NOT NULL,
  `address` varchar(255) NOT NULL,
  `shoulder` longtext DEFAULT NULL,
  `chest` longtext DEFAULT NULL,
  `waist` longtext DEFAULT NULL,
  `sleeve_length` longtext DEFAULT NULL,
  `shirt_length` longtext DEFAULT NULL,
  `notes` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `account_id` bigint(20) DEFAULT NULL,
  `phone_index` varchar(64) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `backoffice_customer_account_id_3f5db775_fk_accounts_` (`account_id`),
  KEY `backoffice_customer_phone_index_12d5d1cc` (`phone_index`),
  CONSTRAINT `backoffice_customer_account_id_3f5db775_fk_accounts_` FOREIGN KEY (`account_id`) REFERENCES `accounts_customeraccount` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `backoffice_customer` WRITE;
/*!40000 ALTER TABLE `backoffice_customer` DISABLE KEYS */;
INSERT INTO `backoffice_customer` VALUES
(1,'Nguyễn Văn An','aes256gcm$yFPLPZMJJ7Zj4BehqDrOQuxKmOvRDYyxPAXYkamiBtHmO7wgbJw=','an.demo@example.com','12 Bạch Đằng, Hải Châu, Đà Nẵng','aes256gcm$5OHMmPAxMUloj13YR1Cnq+rmwFCXIlfRbLmCYfGnFk0=','aes256gcm$PRUSBa77gGMfZWOrffPnWVq+Z5TUuRfMoZd5jj4n9D0=','aes256gcm$QJ3QideI1Z1r0UdfSQg4LMT2iA5+xye7FBdItQVaMNQ=','aes256gcm$PRPtpwaJGKc7njQJJLyo7qt2HsngoKzwEwdmVRUUYU0=','aes256gcm$RNAebZfNY3bCfBBnMvvfZyW1I+HbDWLpE4pnu0zE1XM=','','2026-12-03 15:27:46.161858',1,'503af68ae2ea9c2043cdd7c98ea94a900d94091007b9c40afba283139039059f'),
(2,'Trần Quốc Bảo','aes256gcm$nKBbfvsmT37pKiCnwv/+6SFXT0NM2FpGu6ZkY/EPXBtAHYBY7S8=','bao.demo@example.com','45 Nguyễn Văn Linh, Thanh Khê, Đà Nẵng','aes256gcm$dXgGY1CdAn8PonJsXukinnsjuKEBwgKagtxTdIccFxk=','aes256gcm$9yAgsXQfObDQ+cUm6kY2E/2Q2yVGS3crLHJmGmtw2ro=','aes256gcm$1WLqEwsNSzmF7aqye/Hrw2wo2KpNqw2h+WtCTZ8OyjU=','aes256gcm$GaU5h+UKEp0pLShOkVgpuJbFnmYBUmu0F8FqYMHUrcg=','aes256gcm$4eVY8geIvwEGef9yqoLEfmi4/+SxWn5oJl07vz0ywWU=','','2026-12-03 15:27:46.162947',NULL,'6b0c28c5cfb024b29d9684c9c56967486464d00da6377c4fbd090d0fd95d4e01'),
(3,'Lê Hoàng Cường','aes256gcm$zcu0HQ/RYlxCr1RVnUEplYBQho1R4HCzHTHUkcH4yrf82tjiZTA=','','8 Lê Duẩn, Hải Châu, Đà Nẵng','aes256gcm$njxmMdxSnu+hqgxE40dJlqugb3BtobNHXmHqsJgq2Js=','aes256gcm$qPrMLlWe2SdkJN67uCmCwOO3diMzF7Xy0A3nCBhETA/p','aes256gcm$lBNb+RdHsVpbP+y8JwMd8T/vtKKu4gVR/hoWX8G/0q0=','aes256gcm$qWo3cOBc2M5HfVKD+xMmPSAB6HFOWoae9DDRRU1Pmeo=','aes256gcm$v1siqJGbcagJp0ZsqEWtblA1gQ0SRBQ2ac7ZusV0qh0=','','2026-12-03 15:27:46.163616',NULL,'4d9651afc1ed0604cb983e308bd5a5caee83a54a8da667c75754f7780c3403eb'),
(4,'Phạm Đức Duy','aes256gcm$zPK9oAjki00eXLEscP7pABCtOLPlG+eOx3yP7bPRm9R5NP3R6jE=','duy.demo@example.com','102 Hùng Vương, Hải Châu, Đà Nẵng','aes256gcm$wJp49Ikj/yYJw93d6rZl/jcpWLhMP35CQxdmWYg4X5o=','aes256gcm$VuYnCf04BfMzo1j6JalnSECPUU0BwWfZ/By0AXj1YYc=','aes256gcm$rZrjtdBwhPbHNOkBnDq+zpKNiOZD+XFvD7S5XuTJNnE=','aes256gcm$bakrlMYCbwlL0Wpp0q7mAOC6VIjPd0t3ddT64tJaW2Y=','aes256gcm$UrCQyeM+YmcecQxVlk6dygAeHeyO+0z8ZnyholptkMA=','','2026-12-03 15:27:46.164154',NULL,'0610743feb7187b5bbb95caab34a36f911b2ab5cab0fd3a7211fe8f5d0e8baaf'),
(5,'Võ Minh Em','aes256gcm$GofTT7io/X4oPmJsUSCxbyjXvDJ2c7nkYduVgJia4w7gVNIGJ9E=','','27 Trần Phú, Hải Châu, Đà Nẵng','aes256gcm$y9a5QVSBOaWXibeeh/mNZYmlBzsEUuzLeCoMZqpDbG8=','aes256gcm$Pv8uxrIKNhwrTPWW5LIRH41dwyl4OXEIaqwyP4bHxYO4','aes256gcm$o41I5eoIJr6hB3sNwZZ8agkTLRCSWA6iA3WdUb2OPWk=','aes256gcm$MP0PZ429iT/C9ttD6dlFHpcaysX3zfsL18sri6Bfqg8=','aes256gcm$iqzoTNSlMvJNkvrH0o5cqFnRzEOjrptfiMP8QpIxWcw=','','2026-12-03 15:27:46.164651',NULL,'77d55a3ec8b30a6a11b337f8ff5ebc00478ac1f7122aea4c4b9f808d5df0120c'),
(6,'Đặng Gia Huy','aes256gcm$ndtdwegHpGgK1GV4EOqbAH2yGG2dn6Aw2iy5p49G1wRQ9YXO46I=','huy.demo@example.com','60 Ngô Quyền, Sơn Trà, Đà Nẵng','aes256gcm$/e6Oeu1rpaF5c1j1T8brPsU1oThI5EqZjzbfyE6W3Z0=','aes256gcm$l8S6WaB0RlZqQVVELnqC8eXPzE6ErhhNG3XSIVAoOjo=','aes256gcm$rEj4NWXRLvJxB/2yg18Ga9Xjrdbey61lSbKNoP8c8jI=','aes256gcm$tN/WLm6OM1M3e6a2rNnJA2aPmoLuFbgFkd7R9YUYT7w=','aes256gcm$AkCaew+OEXoNfYKFwXCN0PP9A9S8eeJmcgUTzDuPzjk=','','2026-12-03 15:27:46.165134',NULL,'0f658b8afd94220076108b9548943820eef739c7317841c2d99cb623282902b8');
/*!40000 ALTER TABLE `backoffice_customer` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `backoffice_servicerequest`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `backoffice_servicerequest` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `service_type` varchar(30) NOT NULL,
  `product_name` varchar(200) NOT NULL,
  `preferred_date` date DEFAULT NULL,
  `preferred_time` time(6) DEFAULT NULL,
  `description` longtext NOT NULL,
  `submitted_measurements` longtext NOT NULL,
  `measurements_verified` tinyint(1) NOT NULL,
  `source` varchar(20) NOT NULL,
  `status` varchar(20) NOT NULL,
  `staff_notes` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `customer_id` bigint(20) NOT NULL,
  `service_details` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`service_details`)),
  PRIMARY KEY (`id`),
  KEY `backoffice_servicere_customer_id_599133de_fk_backoffic` (`customer_id`),
  CONSTRAINT `backoffice_servicere_customer_id_599133de_fk_backoffic` FOREIGN KEY (`customer_id`) REFERENCES `backoffice_customer` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `backoffice_servicerequest` WRITE;
/*!40000 ALTER TABLE `backoffice_servicerequest` DISABLE KEYS */;
INSERT INTO `backoffice_servicerequest` VALUES
(1,'personal','Vest Nam Xanh Than Cổ Điển',NULL,NULL,'Muốn may vest đi làm, vải len xanh than.','aes256gcm$oUCVbDyrw3oqmGYLPgFEdWUlgBKgFnPAIqDaG5NymVutz41dIl1TQyL8tGVFSlURTnxZU37Zakhg3TOkdKzGpNIOXjmVTZH/bNtMklOTOf8JoayC4orbLem9VmWeudifJ3G+WsJE17ARqxfj9UeYl75/eEy7DoWL9A==',0,'website','completed','','2026-12-03 15:27:46.404323','2026-12-03 15:27:46.404332',1,'[]'),
(2,'personal','Suit cưới xám chì',NULL,NULL,'Cưới tháng sau, cần tư vấn vải.','aes256gcm$0StUnknpQ/22bo0fw4QoJqvC81BfNf7XkoE5hWrV',0,'website','processing','','2026-12-03 15:27:46.404861','2026-12-03 15:27:46.404869',2,'[]'),
(3,'corporate','Đồng phục 12 bộ vest cho công ty',NULL,NULL,'12 nhân viên, cần báo giá.','aes256gcm$zrIsSk7ft0+K5wEKcPj2kxmqZnPn8PqBEkeEvWul',0,'website','pending','','2026-12-03 15:27:46.405373','2026-12-03 15:27:46.405386',5,'[]'),
(4,'alteration','Sửa quần âu',NULL,NULL,'Lên lai 2 cm.','aes256gcm$bFrVPl7ji3WwamlveK+V5zR8+yhDCC9mFH6693W4',0,'staff','pending','','2026-12-03 15:27:46.405819','2026-12-03 15:27:46.405826',6,'[]');
/*!40000 ALTER TABLE `backoffice_servicerequest` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `catalog_category`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `catalog_category` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `slug` varchar(80) NOT NULL,
  `description` longtext NOT NULL,
  `sort_order` int(10) unsigned NOT NULL CHECK (`sort_order` >= 0),
  `is_visible` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `slug` (`slug`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `catalog_category` WRITE;
/*!40000 ALTER TABLE `catalog_category` DISABLE KEYS */;
INSERT INTO `catalog_category` VALUES
(1,'Suit','suits','Vest công sở và suit may đo.',1,1,'2026-12-03 15:27:43.318775','2026-12-03 15:27:43.318803'),
(2,'Vest cưới','weddings','',2,1,'2026-12-03 15:27:43.320360','2026-12-03 15:27:43.320377'),
(3,'Áo sơ mi','shirts','',3,1,'2026-12-03 15:27:43.321929','2026-12-03 15:27:43.321951'),
(4,'Áo gile','vests','',4,1,'2026-12-03 15:27:43.323580','2026-12-03 15:27:43.323599'),
(5,'Quần âu','trousers','',5,1,'2026-12-03 15:27:43.325006','2026-12-03 15:27:43.325024'),
(6,'Phụ kiện','accessories','',6,1,'2026-12-03 15:27:43.326582','2026-12-03 15:27:43.326607');
/*!40000 ALTER TABLE `catalog_category` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `catalog_product`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `catalog_product` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL,
  `slug` varchar(120) NOT NULL,
  `description` longtext NOT NULL,
  `price` decimal(12,0) DEFAULT NULL,
  `sell_online` tinyint(1) NOT NULL,
  `is_visible` tinyint(1) NOT NULL,
  `sort_order` int(10) unsigned NOT NULL CHECK (`sort_order` >= 0),
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `category_id` bigint(20) NOT NULL,
  `care_guide` varchar(12) NOT NULL,
  `code` varchar(60) NOT NULL,
  `size_type` varchar(12) NOT NULL,
  `stock` varchar(255) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `slug` (`slug`),
  KEY `catalog_product_category_id_35bf920b_fk_catalog_category_id` (`category_id`),
  CONSTRAINT `catalog_product_category_id_35bf920b_fk_catalog_category_id` FOREIGN KEY (`category_id`) REFERENCES `catalog_category` (`id`),
  CONSTRAINT `product_online_needs_price` CHECK (`sell_online` = 0 or `price` > 0)
) ENGINE=InnoDB AUTO_INCREMENT=58 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `catalog_product` WRITE;
/*!40000 ALTER TABLE `catalog_product` DISABLE KEYS */;
INSERT INTO `catalog_product` VALUES
(1,'Suit Plume tím đậm vân xương cá Super 160\'s','suit-do-ruou-xuong-ca','Bộ suit Plume Iride màu tím đậm, được chế tác từ chất liệu len Super 160\'s với phom dáng regular fit. Sản phẩm sở hữu họa tiết sọc tinh tế, hai đường xẻ sau và ve áo notch lapel. Với phong cách hiện đại cùng cấu trúc nhẹ như không, Plume mang đến vẻ thanh lịch tự nhiên và sự thoải mái, linh hoạt trong từng chuyển động.\nChất liệu Iride nổi bật với hiệu ứng phối màu tinh tế, được tạo nên từ các sợi len có sắc độ tương phản đan xen, tạo nên những sắc thái nhẹ nhàng thay đổi theo ánh sáng. Hiệu ứng thị giác này làm nổi bật vẻ đẹp của chất liệu nhưng vẫn giữ được sự tối giản, tinh tế của trang phục. Một thiết kế kinh điển được tái hiện với nét thanh lịch đương đại, cân bằng giữa hiệu năng, kiểu dáng và tính ứng dụng.\nMã sản phẩm: RA9U23OEA115100 / 814328110\nÁo Jacket\n* Phom dáng Relaxed Fit\n* Áo jacket cấu trúc nhẹ (Deconstructed), đệm vai mỏng\n* Ve áo Notch Lapel\n* 1 túi ngực\n* 2 túi ngoài có nắp\n* Ve áo và túi được khâu thủ công\n* Nút sừng\n* 2 đường xẻ sau\n* Chiều dài áo: 75 cm\n* Chiều rộng vai: 47,5 cm (đo trên size 50)\nQuần\n* Phom quần Theta\n* Đai quần với vòng luồn thắt lưng truyền thống\n* Ly quần (Pinces)\n* Vòng eo: 45 cm\n* Vòng gối: 25 cm\n* Ống quần: 19 cm (đo trên size 50)\nChất liệu & Xuất xứ\n* Chất liệu: 100% len\n* Xuất xứ: Việt Nam',12900000,1,1,0,'2026-12-03 15:27:43.328512','2026-12-03 15:27:43.440707',1,'','RA9U23OEA115100','suit','48:1, 50:2, 52:1'),
(2,'Suit Plume nâu sọc mảnh Super 150\'s','suit-nau-hai-hang-khuy','Bộ suit Plume hai hàng khuy bằng vải flannel len Super 150\'s màu nâu nhạt kẻ sọc dọc, có phom dáng thoải mái (relaxed fit). Áo nổi bật với ve nhọn (peak lapels), hai túi nắp và một túi ngực, tất cả đều được hoàn thiện bằng đường khâu tay tinh tế ở viền. Sự kết hợp giữa họa tiết kẻ sọc cổ điển và độ rủ mềm mại, hiện đại của vải tạo nên vẻ thanh lịch đầy phóng khoáng. Đây là lớp trang phục hoàn thiện lý tưởng cho phong cách ăn mặc tinh tế, tự nhiên và không gò bó.\nMã sản phẩm: RAPZ2COEA052500 / 814328115\nÁo blazer:\n* Áo hai hàng khuy (Double-breasted).\n* Ve nhọn (Peak lapels).\n* Một túi ngực.\n* Hai túi nắp.\n* Ve áo và túi được hoàn thiện bằng đường khâu tay.\n* Khuy bằng sừng.\n* Hai đường xẻ phía sau.\n* Chiều dài áo: 75 cm.\n* Chiều rộng vai (đo từ điểm vai này đến điểm vai kia): 47,5 cm, đo trên size 50.\nQuần:\n* Phom quần Theta.\n* Đai quần với các vòng luồn thắt lưng cổ điển.\n* Ly quần mở (Opened pinces).\n* Vòng eo: 45 cm.\n* Vòng đùi: 35,5 cm.\n* Chiều rộng ống quần: 19 cm, đo trên size 50.\nChất liệu: 100% len.\nXuất xứ: Việt Nam',11900000,1,1,1,'2026-12-03 15:27:43.332326','2026-12-03 15:27:43.444920',1,'','RAPZ2COEA052500','suit','48:1, 50:1, 52:1'),
(3,'Suit Brunico xanh midnight kẻ Glen Plaid Super 160\'s','suit-navy-ke-o-chim','Bộ suit Brunico bằng vải len Super 160\'s màu xanh midnight (xanh navy đậm) họa tiết Glen plaid (kẻ ô Glen), có phom dáng tiêu chuẩn (regular fit). Áo được thiết kế với cấu trúc nách áo thoải mái (eased armhole construction), ve chữ K (notch lapels) và lớp lót hoàn chỉnh, cùng hai đường xẻ phía sau. Quần được trang bị đai luồn thắt lưng, hai túi bên và hai túi sau dạng viền có cài khuy. Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển của Brioni. Với phom dáng cổ điển và kỹ thuật hoàn thiện thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\nMã sản phẩm: RA00DGOAA164100 / 813315895\nÁo blazer:\n* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động.\n* Lót toàn bộ thân áo.\n* Ve chữ K (Notch lapels).\n* Hai đường xẻ phía sau.\n* Một túi ngực.\n* Hai túi nắp.\n* Hai túi trong dạng viền.\n* Một túi trong có cài khuy.\n* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n* Chiều dài áo: 76 cm.\n* Chiều rộng vai: 46,4 cm.\n* Chiều dài tay áo: 65 cm, đo trên size 50.\nQuần:\n* Hai túi bên dạng xéo.\n* Hai túi sau có cài khuy.\n* Đai luồn thắt lưng.\n* Vòng eo: 44 cm.\n* Vòng đùi: 34,5 cm.\n* Chiều rộng ống quần: 20 cm, đo trên size 50.\nChất liệu: 100% len.\nXuất xứ: Việt Nam',12500000,1,1,2,'2026-12-03 15:27:43.336514','2026-12-03 15:27:43.448001',1,'','RA00DGOAA164100','suit','46:1, 48:2, 50:1, 52:1'),
(4,'Suit Plume hai hàng khuy màu be, len Iride','suit-plume-be-hai-hang-khuy','Bộ suit Plume hai hàng khuy bằng len Iride màu be, có phom dáng thoải mái (relaxed fit). Áo blazer được thiết kế theo cấu trúc phi định hình (deconstructed), với lớp đệm vai rất nhẹ, mang lại cảm giác thoải mái và phom dáng mềm mại nhưng vẫn có độ định hình tinh tế. Các đường khâu thủ công dọc phần nách tay và viền lớp lót thể hiện sự tỉ mỉ trong kỹ thuật may đo, trong khi thiết kế hai hàng khuy tạo nên vẻ hiện đại. Quần được thiết kế trên nền phom Theta, với đai luồn thắt lưng cổ điển và ly quần mở, tạo nên đường nét gọn gàng, hiện đại, hài hòa với cấu trúc phóng khoáng của bộ suit.\nVải Iride nổi bật với sự phối sắc tinh tế, được tạo nên từ các sợi có màu sắc tương phản đan xen, tạo ra những sắc độ nhẹ nhàng thay đổi theo ánh sáng. Hiệu ứng thị giác này làm nổi bật vẻ đẹp của chất liệu mà vẫn giữ được sự thanh lịch tối giản của trang phục. Bộ suit mang tinh thần cổ điển được tái diễn giải bằng nét thanh lịch đương đại, cân bằng giữa tính thẩm mỹ, sự thoải mái và công năng trong thiết kế.\nMã sản phẩm: RAPZ15P3B0W3300 / 814121979\nÁo blazer:\n* Phom dáng thoải mái (Relaxed fit).\n* Áo hai hàng khuy (Double-breasted).\n* Áo blazer cấu trúc phi định hình (deconstructed), với lớp đệm vai rất nhẹ.\n* Đường khâu thủ công tại phần nách tay và viền lớp lót.\n* Một túi ngực.\n* Hai túi nắp.\n* Chiều dài áo: 75 cm.\n* Chiều rộng vai: 47,5 cm.\nQuần:\n* Phom quần Theta.\n* Đai luồn thắt lưng cổ điển.\n* Ly quần mở.\n* Vòng eo: 45 cm.\n* Vòng đùi: 35,5 cm.\n* Chiều rộng ống quần: 19 cm, đo trên size 50.\nChất liệu: 100% len.\nXuất xứ: Việt Nam',11500000,1,1,3,'2026-12-03 15:27:43.339175','2026-12-03 15:27:43.451007',1,'','RAPZ15P3B0W3300','suit','50:1, 52:1'),
(5,'Suit Plume Iride Màu Nâu Đậm, Len và Lụa','suit-plume-nau-dam-len-lua','Bộ suit Plume bằng chất liệu len và lụa Iride màu nâu sẫm, có phom dáng thoải mái (relaxed fit). Áo blazer được thiết kế theo cấu trúc phi định hình (deconstructed), hoàn toàn không có lớp lót, với phần đệm vai rất nhẹ nhằm tăng độ mềm mại, độ rủ tự nhiên và sự thoải mái khi mặc. Hai đường xẻ phía sau hỗ trợ cử động linh hoạt, trong khi các đường khâu thủ công dọc phần nách tay và viền lớp lót thể hiện kỹ thuật may đo tinh tế. Quần được thiết kế trên nền phom Theta, với đai luồn thắt lưng cổ điển và ly quần mở, tạo nên đường nét gọn gàng, hiện đại, hài hòa với cấu trúc phóng khoáng của áo blazer.\nVải Iride nổi bật với sự phối sắc tinh tế, được tạo nên từ các sợi có màu sắc tương phản đan xen, tạo ra những sắc độ nhẹ nhàng thay đổi theo ánh sáng. Hiệu ứng thị giác này làm nổi bật vẻ đẹp của chất liệu mà vẫn giữ được sự thanh lịch tối giản của trang phục.\nMã sản phẩm: RA9U1WPDA372400 / 814102424\nÁo blazer:\n* Phom dáng thoải mái (Relaxed fit).\n* Áo blazer cấu trúc phi định hình (deconstructed), với lớp đệm vai rất nhẹ.\n* Đường khâu thủ công tại phần nách tay và viền lớp lót.\n* Một túi ngực.\n* Hai túi nắp.\n* Hai đường xẻ phía sau.\n* Không có lớp lót (Unlined).\n* Chiều rộng vai: 47,5 cm.\n* Chiều dài áo: 75 cm, đo trên size 50.\nQuần:\n* Phom quần Theta.\n* Đai luồn thắt lưng cổ điển.\n* Ly quần mở (Open pleats).\n* Vòng eo: 45 cm.\n* Vòng đùi: 35,5 cm.\n* Chiều rộng ống quần: 19 cm, đo trên size 50.\nChất liệu:\n* 90% len.\n* 10% lụa.\nXuất xứ: Việt Nam',13900000,1,1,4,'2026-12-03 15:27:43.342021','2026-12-03 15:27:43.454081',1,'','RA9U1WPDA372400','suit','48:1, 50:1'),
(6,'Suit Brunico xám vân sharkskin len Escorial','suit-brunico-xam-sharkskin','Bộ suit Brunico bằng len Escorial màu xám, họa tiết sharkskin (vân dệt xương cá mịn/hiệu ứng bề mặt đan chéo), có phom dáng tiêu chuẩn (regular fit). Áo blazer được lót toàn bộ, nổi bật với ve chữ K (notch lapels), cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động và hai đường xẻ phía sau, kết hợp giữa phom dáng chỉn chu và sự thoải mái khi mặc. Quần được thiết kế với đai luồn thắt lưng, túi bên và hai túi sau dạng viền có cài khuy.\nRa mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển. Với phom dáng cổ điển và kỹ thuật hoàn thiện thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\nMã sản phẩm: RA008VO2A771300 / 814138138\nÁo blazer:\n* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động.\n* Lót toàn bộ thân áo.\n* Ve chữ K (Notch lapels).\n* Hai đường xẻ phía sau.\n* Một túi ngực.\n* Hai túi nắp.\n* Hai túi trong dạng viền.\n* Một túi trong có cài khuy.\n* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n* Chiều dài áo: 76 cm.\n* Chiều rộng vai: 46,4 cm.\n* Chiều dài tay áo: 65 cm, đo trên size 50.\nQuần:\n* Hai túi bên dạng xéo.\n* Hai túi sau có cài khuy.\n* Đai luồn thắt lưng.\n* Vòng eo: 44 cm.\n* Vòng đùi: 34,5 cm.\n* Chiều rộng ống quần: 20 cm, đo trên size 50.\nChất liệu: 100% len Escorial.\nXuất xứ: Việt Nam',14500000,1,1,5,'2026-12-03 15:27:43.344212','2026-12-03 15:27:43.456904',1,'','RA008VO2A771300','suit','48:1, 50:2, 54:1'),
(7,'Suit Brunico xám than vân xương cá Super 150\'s wool','suit-brunico-xam-than-xuong-ca','Bộ suit Brunico bằng vải len Super 150\'s màu xám than (charcoal grey), họa tiết xương cá (herringbone), có phom dáng tiêu chuẩn (regular fit). Áo blazer được lót toàn bộ, nổi bật với ve chữ K (notch lapels), cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động và hai đường xẻ phía sau. Quần được thiết kế với đai luồn thắt lưng, hai túi bên và hai túi sau dạng viền có cài khuy.\nRa mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển. Với phom dáng cổ điển và kỹ thuật hoàn thiện thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\nMã sản phẩm: RA0034PBA291100 / 813656410\nÁo blazer:\n* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động.\n* Lót toàn bộ thân áo.\n* Ve chữ K (Notch lapels).\n* Hai đường xẻ phía sau.\n* Một túi ngực.\n* Hai túi nắp.\n* Hai túi trong dạng viền.\n* Một túi trong có cài khuy.\n* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n* Chiều dài áo: 76 cm.\n* Chiều rộng vai: 46,4 cm.\n* Chiều dài tay áo: 65 cm, đo trên size 50.\nQuần:\n* Hai túi bên dạng xéo.\n* Hai túi sau có cài khuy.\n* Đai luồn thắt lưng.\n* Vòng eo: 44 cm.\n* Vòng đùi: 34,5 cm.\n* Chiều rộng ống quần: 20 cm, đo trên size 50.\nChất liệu: 100% len.\nXuất xứ: Việt Nam',10900000,1,1,6,'2026-12-03 15:27:43.346846','2026-12-03 15:27:43.459515',1,'','RA0034PBA291100','suit','46:1, 48:1, 50:1, 52:1, 54:1'),
(8,'Suit Brunico Essential Màu Xanh Midnight, Vải Gabardine Len Super 160\'s','suit-brunico-essential-xanh-midnight','Bộ suit Brunico Essential bằng vải len Super 160’s màu xanh midnight (xanh navy đậm), nổi bật với ve chữ K (notch lapels), thiết kế hai khuy, hai túi nắp và hai đường xẻ phía sau. Ra mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển của Brioni. Với phom dáng cổ điển và kỹ thuật chế tác hoàn toàn thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\nMã sản phẩm: RA000LP5AMJ0000 / 807350588\nÁo blazer:\n* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động (eased armhole construction).\n* Lót toàn bộ thân áo.\n* Hai đường xẻ phía sau.\n* Chiều dài áo: 76 cm.\n* Chiều rộng vai: 46,4 cm.\n* Chiều dài tay áo: 65 cm, đo trên size 50.\nChất liệu: 100% len Super 160’s.\nXuất xứ: Việt Nam',9900000,1,1,7,'2026-12-03 15:27:43.462067','2026-12-03 15:27:43.462085',1,'','RA000LP5AMJ0000','suit','48:2, 50:2, 52:1'),
(9,'Suit Brunico Kẻ Ô Cửa Sổ Màu Xám, Len Super 160\'s và Lụa','suit-brunico-xam-ke-o-cua-so','Bộ suit Brunico bằng vải len Super 160\'s pha lụa, màu xám họa tiết ô cửa sổ (window pane). Áo blazer được lót toàn bộ, có phom dáng tiêu chuẩn (regular fit) với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động, ve chữ K (notch lapels) và hai đường xẻ phía sau. Áo gồm một túi ngực, hai túi nắp, hai túi trong dạng viền và một túi trong có cài khuy, cùng các đường khâu thủ công tại ve áo, túi và viền lớp lót. Quần được thiết kế với hai túi bên dạng xéo, hai túi sau có cài khuy và đai luồn thắt lưng.\nRa mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển. Với phom dáng cổ điển và kỹ thuật chế tác hoàn toàn thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của Brioni.\nMã sản phẩm: RA005UOCA391400 / 813546846\nÁo blazer:\n* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động.\n* Lót toàn bộ thân áo.\n* Ve chữ K (Notch lapels).\n* Hai đường xẻ phía sau.\n* Một túi ngực.\n* Hai túi nắp.\n* Hai túi trong dạng viền.\n* Một túi trong có cài khuy.\n* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n* Chiều dài áo: 76 cm.\n* Chiều rộng vai: 46,4 cm.\n* Chiều dài tay áo: 65 cm.\nQuần:\n* Hai túi bên dạng xéo.\n* Hai túi sau có cài khuy.\n* Đai luồn thắt lưng.\n* Vòng eo: 44 cm.\n* Vòng đùi: 34,5 cm.\n* Chiều rộng ống quần: 20 cm.\nChất liệu:\n* 83% len.\n* 17% lụa.\nXuất xứ: Việt Nam',13500000,1,1,8,'2026-12-03 15:27:43.464902','2026-12-03 15:27:43.464917',1,'','RA005UOCA391400','suit','50:1, 52:1'),
(10,'Suit Brunico Xanh Navy Kẻ Carô, Len Escorial','suit-brunico-navy-ke-caro','Bộ suit Brunico bằng len Escorial màu xanh navy họa tiết kẻ ô (checked). Áo blazer được lót toàn bộ, có phom dáng tiêu chuẩn (regular fit) với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động, ve chữ K (notch lapels) và hai đường xẻ phía sau. Áo gồm một túi ngực, hai túi nắp, hai túi trong dạng viền và một túi trong có cài khuy. Quần được thiết kế với hai túi bên dạng xéo, hai túi sau có cài khuy và đai luồn thắt lưng.\nRa mắt từ năm 2010, Brunico đã trở thành một thiết kế kinh điển của Brioni. Với phom dáng cổ điển và kỹ thuật chế tác thủ công, bộ suit thể hiện tinh hoa nghệ thuật may đo của thương hiệu.\nMã sản phẩm: RA001CPCA094100 / 813741984\nÁo blazer:\n* Phom dáng tiêu chuẩn (Regular fit), với cấu trúc nách áo được thiết kế tạo sự thoải mái khi cử động.\n* Lót toàn bộ thân áo.\n* Ve chữ K (Notch lapels).\n* Hai đường xẻ phía sau.\n* Một túi ngực.\n* Hai túi nắp.\n* Hai túi trong dạng viền.\n* Một túi trong có cài khuy.\n* Đường khâu thủ công tại ve áo, túi và viền lớp lót.\n* Chiều dài áo: 76 cm.\n* Chiều rộng vai: 46,4 cm.\n* Chiều dài tay áo: 65 cm, đo trên size 50.\nQuần:\n* Hai túi bên dạng xéo.\n* Hai túi sau có cài khuy.\n* Đai luồn thắt lưng.\n* Vòng eo: 44 cm.\n* Vòng đùi: 34,5 cm.\n* Chiều rộng ống quần: 20 cm, đo trên size 50.\nChất liệu: 100% len Escorial.\nXuất xứ: Việt Nam.',14900000,1,1,9,'2026-12-03 15:27:43.468600','2026-12-03 15:27:43.468616',1,'','RA001CPCA094100','suit','48:1, 50:1, 56:1'),
(11,'Bộ Suit Nam Brunico Len Super 210\'s Màu Xanh Navy Kẻ Sọc Dọc','suit-brunico-navy-soc-doc-210','Bộ suit nam Brunico bằng len Super 210\'s màu xanh navy kẻ sọc dọc. Thiết kế ve áo chữ K, hai khuy cài, túi nắp hai bên và hai đường xẻ phía sau. Ra mắt năm 2010, Brunico đã trở thành một trong những dòng suit đặc trưng của Brioni. Sở hữu phom dáng cổ điển cùng kỹ thuật may đo hoàn toàn thủ công, sản phẩm thể hiện tinh hoa may đo của thương hiệu. Chất liệu len Super 210\'s có sợi len siêu mảnh, mang lại bề mặt vải mềm mại và tinh tế.\nThông tin sản phẩm\n* Mã sản phẩm: RA001CPBA684100\n* Mã tham chiếu: 813306084\n* Phom dáng: Brioni Iconic Fit, Regular Fit\n* Cấu trúc vai: Nách áo được xử lý tạo độ thoải mái\n* Lớp lót: Toàn phần\n* Đường xẻ: Hai đường xẻ phía sau\n* Chiều dài áo: 76 cm\n* Ống quần: 20 cm (đo trên size 50)\nChất liệu: 100% len\nXuất xứ: Việt Nam',19900000,1,1,10,'2026-12-03 15:27:43.471428','2026-12-03 15:27:43.471443',1,'','RA001CPBA684100','suit','48:1, 50:2, 52:1'),
(12,'Bộ Suit Nam Brunico Len Super 160\'s Màu Đen Cổ Điển','suit-brunico-den-160','Bộ suit nam Brunico bằng len Super 160\'s màu đen, thiết kế ve áo chữ K, hai khuy cài, túi nắp hai bên và hai đường xẻ phía sau. Ra mắt năm 2010, dòng Brunico đã trở thành thiết kế đặc trưng của Brioni. Sở hữu phom dáng cổ điển cùng kỹ thuật may hoàn toàn thủ công, sản phẩm thể hiện tinh hoa nghệ thuật may đo của thương hiệu.\nThông tin sản phẩm\n* Mã sản phẩm: RA000MP5ANA0000\n* Mã tham chiếu: 807350591\n* Phom dáng: Regular Fit, cấu trúc nách áo tạo sự thoải mái\n* Lớp lót: Toàn phần\n* Đường xẻ: Hai đường xẻ phía sau\n* Chiều dài áo: 76 cm\n* Vai áo: 46,4 cm\n* Chiều dài tay áo: 65 cm (đo trên size 50)\nChất liệu: 100% len\nXuất xứ: Việt Nam',14900000,1,1,11,'2026-12-03 15:27:43.474401','2026-12-03 15:27:43.474418',1,'','RA000MP5ANA0000','suit','46:1, 48:1, 50:2, 52:1'),
(13,'Bộ Suit Nam Brunico Len Super 150\'s Họa Tiết Xương Cá Màu Xanh Navy','suit-brunico-navy-xuong-ca-150','Bộ suit nam Brunico bằng len Super 150\'s màu xanh navy, họa tiết xương cá. Thiết kế ve áo chữ K, hai khuy cài, túi nắp hai bên và hai đường xẻ phía sau. Ra mắt năm 2010, dòng Brunico đã trở thành thiết kế đặc trưng của Brioni. Sở hữu phom dáng cổ điển cùng kỹ thuật may hoàn toàn thủ công, sản phẩm thể hiện tinh hoa nghệ thuật may đo của thương hiệu.\nThông tin sản phẩm\n* Mã sản phẩm: RA005DPBA294100\n* Mã tham chiếu: 813307020\n* Phom dáng: Brioni Iconic Fit, Regular Fit\n* Cấu trúc nách áo: Tạo độ thoải mái khi vận động\n* Lớp lót: Toàn phần\n* Đường xẻ: Hai đường xẻ phía sau\n* Chiều dài áo: 76 cm\n* Ống quần: 20 cm (đo trên size 50)\n* Nguồn gốc len: 100% len từ các nguồn được xác minh, đáp ứng tiêu chuẩn môi trường và xã hội cao hơn.\nChất liệu: 100% len\nXuất xứ: Việt Nam',15900000,1,1,12,'2026-12-03 15:27:43.477558','2026-12-03 15:27:43.477573',1,'','RA005DPBA294100','suit','48:1, 50:2, 52:1'),
(14,'Áo blazer Virgilio màu trắng bằng len Barathea Super 160\'s','blazer-virgilio-trang-barathea','Áo blazer Virgilio màu trắng được chế tác từ vải len Barathea Super 160\'s, nổi bật với ve áo nhọn (peak lapel), túi áo và nút áo bằng lụa tương phản. Thiết kế được lót hoàn toàn bên trong, thể hiện những chi tiết đặc trưng của dòng blazer dành cho trang phục dạ tiệc. Sự kết hợp giữa nét thanh lịch cổ điển và những chi tiết hiện đại tạo nên phong cách tinh tế cho mẫu áo.\nĐược đặt tên theo nhà thơ La Mã cổ đại, mẫu blazer Virgilio đánh dấu kỷ niệm 75 năm thành lập Maison, tôn vinh tay nghề chế tác và giá trị thẩm mỹ vượt thời gian.\nThông tin sản phẩm\n* Mã sản phẩm: REQV0MP6A0M9000\n* Mã tham chiếu: 814337781\n* Ve áo nhọn (Peak lapels)\n* Ve áo, túi áo và nút áo bằng lụa tương phản\n* 1 túi ngực\n* 2 túi ngoài viền bằng lụa (jet silk pockets)\n* 2 túi dọc bên trong\n* 2 đường xẻ phía sau\n* Lót toàn bộ bên trong\n* Chiều dài áo: 76 cm\n* Khoảng cách giữa hai điểm vai: 46,4 cm, đo trên size 50\nChất liệu: 100% len\nXuất xứ: Việt Nam',16900000,1,1,0,'2026-12-03 15:27:43.481403','2026-12-03 15:27:43.481419',2,'','REQV0MP6A0M9000','suit','48:1, 50:2, 52:1'),
(15,'Suit Brunico màu xanh navy bằng len họa tiết Glen Plaid','suit-brunico-navy-glen-plaid','Bộ suit Brunico màu xanh navy họa tiết Glen Plaid bằng len, với phom dáng regular fit. Áo khoác được lót toàn bộ bên trong, thiết kế ve áo notch lapel và hai đường xẻ phía sau. Quần có thiết kế mặt trước phẳng, kết hợp phom ống thẳng. Sự kết hợp giữa kỹ thuật may đo cổ điển và họa tiết Glen Plaid tinh tế tạo nên vẻ thanh lịch, chỉn chu cho trang phục formal.\nMã sản phẩm: RA000MOEA514100\nMã tham chiếu: 814295515\nÁo khoác (Jacket)\n* Phom Brioni Iconic\n* Ve áo notch lapel (ve chữ V)\n* 1 túi ngực\n* 2 túi ngoài có nắp\n* Lót toàn bộ bên trong\n* 2 đường xẻ phía sau\n* Chiều dài áo: 76 cm\n* Khoảng cách giữa hai điểm vai: 46,4 cm, đo trên size 50\nQuần (Trousers)\n* Đai luồn thắt lưng\n* Ly quần mở (Opened pinces)\n* Vòng eo: 44 cm\n* Vòng đùi: 34,5 cm\n* Rộng ống: 20 cm, đo trên size 50\nChất liệu: 100% len\nXuất xứ: Việt Nam',14500000,1,1,1,'2026-12-03 15:27:43.484256','2026-12-03 15:27:43.484271',2,'','RA000MOEA514100','suit','48:1, 50:2, 52:1'),
(16,'Blazer Virgilio màu Bordeaux bằng nhung cotton','blazer-virgilio-bordeaux-nhung','Áo blazer Virgilio màu đỏ Bordeaux bằng nhung cotton. Thiết kế blazer một hàng khuy với ve áo nhọn (peak lapels), 1 túi ngực, 2 túi ngoài dạng viền và 2 túi bên trong, trong đó 1 túi có khóa cài nút. Hai đường xẻ phía sau tạo sự thoải mái khi vận động. Các nút bọc vải tinh tế ở thân áo và cổ tay, cùng đường chỉ may trang trí trên viền lớp lót, ve áo và cổ tay, hoàn thiện vẻ thanh lịch và sang trọng của thiết kế. Mẫu blazer lý tưởng khi kết hợp cùng áo sơ mi và nơ cổ (bow tie) trong những dịp trang trọng.\nMã sản phẩm: RGGB1COA0256100\nMã tham chiếu: 813588463\nThông tin sản phẩm\n* Dòng Virgilio Base\n* Blazer một hàng khuy (Single-breasted)\n* Ve áo nhọn (Peak lapels)\n* Nút bọc vải ở thân trước và cổ tay\n* 1 túi ngực\n* 2 túi ngoài dạng viền (jet pockets)\n* 2 túi bên trong, trong đó 1 túi có khóa cài nút\n* 2 đường xẻ phía sau\n* Đường chỉ may trang trí trên viền lớp lót, ve áo và cổ tay\n* Chiều dài áo: 76 cm\n* Ngang vai: 46,4 cm\n* Nửa vòng eo: 50,5 cm, đo trên size 50\nChất liệu: 100% cotton\nXuất xứ: Việt Nam',13900000,1,1,2,'2026-12-03 15:27:43.487301','2026-12-03 15:27:43.487316',2,'','RGGB1COA0256100','suit','48:1, 50:1, 52:1'),
(17,'Tuxedo màu đen bằng len Barathea Super 160\'s','tuxedo-den-barathea-ve-sam','Bộ tuxedo màu đen bằng len Barathea Super 160\'s, là biểu tượng của phong cách trang phục dạ tiệc thanh lịch và tinh tế. Áo blazer nổi bật với thiết kế ve cổ sam (shawl lapel) bằng lụa, kết hợp cùng các nút bọc vải đồng điệu ở thân trước và cổ tay. Thiết kế hoàn thiện với 1 túi ngực và 2 túi ngoài dạng viền. Quần có thiết kế mặt trước phẳng, gồm 2 túi bên và 2 túi sau dạng viền có nút cài, kết hợp dải satin chạy dọc hai bên ống quần, tôn lên nét trang trọng đặc trưng của tuxedo. Mang tinh thần vượt thời gian của phong cách Black Tie, bộ trang phục thể hiện những chuẩn mực tinh hoa trong nghệ thuật may đo trang phục dạ tiệc của Brioni.\nMã sản phẩm: RT051SP6A0M0000\nMã tham chiếu: 810289485\nÁo blazer (Blazer)\n* Ve cổ sam bằng lụa (Shawl lapels)\n* Thiết kế một hàng khuy (Single-breasted)\n* 1 túi ngực\n* 2 túi ngoài dạng viền (Jet pockets)\n* Nút bọc vải ở thân trước và cổ tay\nQuần (Trousers)\n* Thiết kế mặt trước phẳng (Flat front)\n* Dải satin chạy dọc hai bên ống quần (Satin band)\nChất liệu: 100% len\nXuất xứ: Việt Nam',18500000,1,1,3,'2026-12-03 15:27:43.490146','2026-12-03 15:27:43.490162',2,'','RT051SP6A0M0000','suit','48:1, 50:2, 52:1'),
(18,'Tuxedo Policleto màu đen bằng len Super 160\'s','tuxedo-policleto-den','Bộ tuxedo Policleto màu đen bằng len Super 160\'s, thuộc bộ sưu tập Brioni Essential Wardrobe, mang phong cách trang phục dạ tiệc cổ điển và thanh lịch. Áo khoác thiết kế một hàng hai khuy, nổi bật với ve áo nhọn (peak lapel) phủ satin sang trọng. Quần đi kèm có phom dáng regular fit, được thiết kế với dải satin chạy dọc hai bên ống quần và lớp lót bên trong phần cạp, mang lại sự thoải mái khi mặc. Sự kết hợp giữa kỹ thuật may đo truyền thống và chất liệu len cao cấp tạo nên vẻ ngoài chỉn chu, phù hợp với những dịp trang trọng.\nMã sản phẩm: RT030LP6A0M0000\nMã tham chiếu: 807718800\nThông tin sản phẩm\n* Phom dáng Regular fit\n* Áo khoác một hàng hai khuy (Single-breasted, two-button)\n* Ve áo nhọn phủ satin (Satin peak lapels)\n* Quần có dải satin chạy dọc hai bên ống\n* Lót toàn bộ bên trong\n* Phần cạp quần có lớp lót tăng sự thoải mái\n* Chiều dài áo: 76 cm, đo trên size 50\nChất liệu: 100% len\nXuất xứ: Việt Nam',17500000,1,1,4,'2026-12-03 15:27:43.493103','2026-12-03 15:27:43.493121',2,'','RT030LP6A0M0000','suit','46:1, 48:1, 50:2, 52:1'),
(19,'Tuxedo Policleto màu xanh midnight blue bằng len Super 160\'s','tuxedo-policleto-midnight','Bộ tuxedo Policleto màu xanh midnight blue bằng len Super 160\'s, thuộc bộ sưu tập Brioni Essential Wardrobe, mang phong cách trang phục dạ tiệc cổ điển và thanh lịch. Áo khoác thiết kế một hàng hai khuy, nổi bật với ve áo nhọn phủ satin sang trọng. Quần đi kèm có phom dáng regular fit, được thiết kế với dải satin chạy dọc hai bên ống quần và lớp lót bên trong phần cạp, mang lại sự thoải mái khi mặc. Sắc xanh midnight blue trầm sâu kết hợp cùng những chi tiết satin tinh tế tạo nên vẻ lịch lãm, sang trọng cho những dịp trang trọng.\nMã sản phẩm: RT030LO5E0K0000\nMã tham chiếu: 810254824\nThông tin sản phẩm\n* Phom dáng Regular fit\n* Áo khoác một hàng hai khuy (Single-breasted, two-button)\n* Ve áo nhọn phủ satin (Satin peak lapels)\n* Quần có dải satin chạy dọc hai bên ống\n* Lót toàn bộ bên trong\n* Phần cạp quần có lớp lót tăng sự thoải mái\n* Chiều dài áo: 76 cm, đo trên size 50\nChất liệu: 100% len\nXuất xứ: Việt Nam',17500000,1,1,5,'2026-12-03 15:27:43.496895','2026-12-03 15:27:43.496910',2,'','RT030LO5E0K0000','suit','48:1, 50:2, 52:1'),
(20,'Suit ba mảnh Brunico màu xanh navy họa tiết Windowpane','suit-ba-manh-brunico-navy-windowpane','Bộ suit ba mảnh Brunico màu xanh navy họa tiết Windowpane, gồm áo khoác, áo gile và quần cùng chất vải. Họa tiết kẻ ô Windowpane chìm trên nền navy sẫm mang lại vẻ lịch lãm, chỉn chu cho tiệc cưới và những dịp trang trọng.\nÁo khoác (Jacket)\n* Ve áo notch lapel (ve chữ V)\n* Một hàng hai khuy\n* 1 túi ngực\n* 2 túi ngoài có nắp\nÁo gile (Waistcoat)\n* Cổ chữ V, cài khuy\nQuần (Trousers)\n* Đai luồn thắt lưng\n* 2 túi sau viền có nút cài\nXuất xứ: Việt Nam',16500000,1,1,6,'2026-12-03 15:27:43.500123','2026-12-03 15:27:43.500140',2,'','','suit','48:1, 50:1, 52:1'),
(21,'Suit Lipari màu nâu bằng len Super 160\'s (Double-breasted)','suit-lipari-nau-hai-hang-khuy','Bộ suit Lipari màu nâu bằng len Super 160\'s, thiết kế hai hàng khuy với họa tiết Glen Plaid đồng tông tinh tế. Sở hữu gam màu nâu trầm mang sắc thái thanh lịch, bộ suit được lót hoàn toàn bên trong, kết hợp phom dáng regular fit cùng cấu trúc vòng nách được điều chỉnh nhằm tăng sự thoải mái và linh hoạt khi vận động.\nÁo khoác nổi bật với thiết kế hai hàng khuy, ve áo nhọn (peak lapel), hai túi đắp phía trước, một túi ngực và hai đường xẻ bên hông. Quần đi kèm có hai túi xéo hai bên, hai túi sau có nút cài và đai luồn thắt lưng. Sự kết hợp giữa kỹ thuật may đo cổ điển và những đường nét hiện đại tạo nên tổng thể vượt thời gian nhưng vẫn mang tinh thần đương đại.\nMã sản phẩm: RA010RODA092500\nMã tham chiếu: 813950262\nÁo khoác (Jacket)\n* Thiết kế hai hàng khuy (Double-breasted)\n* Phom dáng Regular fit với cấu trúc vòng nách được điều chỉnh tăng sự thoải mái\n* 2 túi đắp phía trước (Patch pockets)\n* Ve áo nhọn (Peak lapels)\n* 1 túi ngực\n* 2 đường xẻ bên hông\n* Lót toàn bộ bên trong\n* Khoảng cách giữa hai điểm vai: 46,4 cm\n* Chiều dài tay áo: 65 cm\n* Chiều dài áo: 76 cm, đo trên size 50\nQuần (Trousers)\n* Đai luồn thắt lưng\n* 2 túi bên hông\n* 2 túi sau có nút cài\n* Rộng ống: 20 cm\n* Vòng đùi: 34,5 cm\n* Vòng eo: 44 cm, đo trên size 50\nChất liệu: 100% len\nXuất xứ: Việt Nam',15900000,1,1,7,'2026-12-03 15:27:43.503750','2026-12-03 15:27:43.503766',2,'','RA010RODA092500','suit','48:1, 50:2, 52:1'),
(22,'Suit Lipari màu xanh navy bằng len dệt Twill (Double-breasted)','suit-lipari-navy-twill','Bộ suit Lipari màu xanh navy bằng len dệt Twill, thiết kế hai hàng khuy. Bộ suit được lót hoàn toàn bên trong, sở hữu phom dáng regular fit mang lại vẻ ngoài chỉn chu và thoải mái. Áo khoác nổi bật với ve áo nhọn (peak lapel), cấu trúc vòng nách được điều chỉnh nhằm tăng sự linh hoạt khi vận động và hai đường xẻ phía sau. Quần đi kèm được hoàn thiện với đai luồn thắt lưng và các túi xéo hai bên. Sự kết hợp giữa kỹ thuật may đo cổ điển và chất liệu len dệt Twill tạo nên phong cách thanh lịch, phù hợp với nhiều dịp trang trọng.\nMã sản phẩm: RA010LP5AMJ0000\nMã tham chiếu: 814159496\nÁo khoác (Blazer)\n* Phom dáng Regular fit\n* Thiết kế hai hàng khuy (Double-breasted)\n* Ve áo nhọn (Peak lapels)\n* 1 túi ngực\n* 2 túi ngoài có nắp (Flap pockets)\n* 2 đường xẻ phía sau\n* Lót toàn bộ bên trong\nQuần (Trousers)\n* Phần cạp kéo dài, đóng bằng nút cài (Extended waistband with button closure)\n* Đai luồn thắt lưng\n* 2 túi bên hông\n* 2 túi sau dạng viền có nút cài\nChất liệu: 100% len\nXuất xứ: Việt Nam',15500000,1,1,8,'2026-12-03 15:27:43.506747','2026-12-03 15:27:43.506762',2,'','RA010LP5AMJ0000','suit','48:1, 50:1, 52:1'),
(23,'Suit Nam Brunico Len Super 210\'s Màu Xanh Navy Họa Tiết Kẻ Ô Windowpane','suit-brunico-navy-windowpane-210','Suit Brunico xanh navy họa tiết kẻ ô Windowpane bằng len Super 210\'s. Bộ suit được lót toàn bộ bên trong, sở hữu phom dáng regular fit cùng cấu trúc vòng nách được điều chỉnh để tăng sự thoải mái khi vận động. Áo khoác nổi bật với ve áo chữ K (notch lapel), hai đường xẻ phía sau và hệ thống túi được bố trí tinh tế. Quần đi kèm có hai túi xéo bên hông, hai túi sau đóng bằng nút cài và đai luồn thắt lưng.\nRa mắt từ năm 2010, Brunico đã trở thành một trong những thiết kế suit đặc trưng của Brioni. Với phom dáng cổ điển và kỹ thuật hoàn thiện hoàn toàn bằng tay, Brunico thể hiện rõ nét sự tinh xảo trong nghệ thuật may đo của thương hiệu.\nMã sản phẩm: RA000RODA064100\nMã tham chiếu: 813905846\nÁo khoác (Jacket)\n* Phom dáng Regular fit, cấu trúc vòng nách được điều chỉnh để tăng sự thoải mái\n* Lót toàn bộ bên trong\n* Ve áo chữ K (Notch lapels)\n* 2 đường xẻ phía sau\n* 1 túi ngực\n* 2 túi ngoài có nắp (Flap pockets)\n* 2 túi trong dạng viền (Internal jet pockets)\n* 1 túi trong có nút cài\n* Đường khâu thủ công tại ve áo, các túi và mép lớp lót\n* Chiều dài áo: 76 cm\n* Ngang vai: 46,4 cm\n* Chiều dài tay áo: 65 cm\nQuần (Trousers)\n* 2 túi xéo hai bên\n* 2 túi sau có nút cài\n* Đai luồn thắt lưng\n* Vòng eo: 44 cm\n* Vòng đùi: 34,5 cm\n* Rộng ống: 20 cm\nCác số đo được cung cấp cho sản phẩm size 50.\nChất liệu: 100% len\nXuất xứ: Việt Nam',19900000,1,1,9,'2026-12-03 15:27:43.509658','2026-12-03 15:27:43.509672',2,'','RA000RODA064100','suit','48:1, 50:1, 52:1'),
(24,'Áo Sơ Mi Nam Trắng Essential Cotton Poplin Tay French Cuff','so-mi-evening-trang-french-cuff','Áo sơ mi evening Essential màu trắng được may từ vải cotton poplin cao cấp, thiết kế nẹp che khuy phía trước với hàng khuy xà cừ ẩn và cổ tay French Cuff. Phom dáng Regular Fit mang lại cảm giác mềm mại, thoáng mát và nhẹ nhàng khi mặc.\nThông tin sản phẩm\n* Mã sản phẩm: RCX00LPZ0249000\n* Mã tham chiếu: 812848221\n* Phom dáng: Regular Fit\n* Thiết kế: Nẹp áo phía trước che khuy\n* Đường may viền: 1 mm\nChất liệu: 100% Cotton\nXuất xứ: Việt Nam',3900000,1,1,0,'2026-12-03 15:27:43.512212','2026-12-03 15:27:43.512228',3,'','RCX00LPZ0249000','shirt','39:1, 40:2, 41:1, 42:1'),
(25,'Áo Sơ Mi Nam Evening Essential Cotton Đen Tay French Cuff','so-mi-evening-den-french-cuff','Áo sơ mi evening Essential màu đen được may từ chất liệu cotton poplin cao cấp, thiết kế nẹp che khuy phía trước với hàng khuy xà cừ ẩn và cổ tay French Cuff. Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da.\nThông tin sản phẩm\n* Mã sản phẩm: RCX00LPZ0241000\n* Mã tham chiếu: 812848237\n* Phom dáng: Regular Fit\n* Thiết kế: Nẹp áo phía trước che khuy\n* Đường may viền: 1 mm\nChất liệu: 100% Cotton\nXuất xứ: Việt Nam',3900000,1,1,1,'2026-12-03 15:27:43.517494','2026-12-03 15:27:43.517511',3,'','RCX00LPZ0241000','shirt','39:1, 40:1, 41:2'),
(26,'Áo Sơ Mi Nam Evening Lụa Cao Cấp Màu Nâu Đậm','so-mi-evening-lua-nau-dam','Áo sơ mi evening màu nâu đậm được chế tác từ chất liệu lụa 100% cao cấp, thiết kế nẹp che khuy phía trước cùng cổ tay French Cuff sử dụng khuy măng sét. Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da.\nThông tin sản phẩm\n* Mã sản phẩm: RCX00LOE41B2500\n* Mã tham chiếu: 814332411\n* Phom dáng: Regular Fit\n* Thiết kế: Nẹp áo phía trước che khuy\n* Cổ tay: Thiết kế dành cho khuy măng sét\n* Chiều cao cổ áo: 3,4 cm\n* Độ dài đầu cổ: 7,7 cm\n* Độ rộng cổ: 13,2 cm (đo trên size 50)\nChất liệu: 100% Silk (lụa)\nXuất xứ: Việt Nam',6900000,1,1,2,'2026-12-03 15:27:43.523376','2026-12-03 15:27:43.523393',3,'silk','RCX00LOE41B2500','shirt','39:1, 40:1, 41:1'),
(27,'Áo Sơ Mi Nam Evening Cotton Twill Màu Nâu Đậm','so-mi-evening-twill-nau-dam','Áo sơ mi evening màu nâu đậm được may từ chất liệu cotton twill cao cấp, thiết kế nẹp che khuy phía trước với hàng khuy xà cừ ẩn và cổ tay French Cuff. Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng khi mặc.\nThông tin sản phẩm\n* Mã sản phẩm: RCX00LOD0012500\n* Mã tham chiếu: 813985705\n* Phom dáng: Regular Fit\n* Thiết kế: Nẹp áo phía trước che khuy, khuy xà cừ ẩn\nChất liệu: 100% Cotton\nXuất xứ: Việt Nam',4200000,1,1,3,'2026-12-03 15:27:43.527267','2026-12-03 15:27:43.527282',3,'','RCX00LOD0012500','shirt','40:2, 41:1, 42:1'),
(28,'Áo Sơ Mi Nam Formal Essential Cotton Màu Xanh Da Trời Tay French Cuff','so-mi-formal-xanh-da-troi-french-cuff','Áo sơ mi formal Essential màu xanh da trời được may từ chất liệu cotton poplin cao cấp, thiết kế cổ nhọn (Point Collar) kết hợp cổ tay French Cuff. Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da, phù hợp với phong cách thanh lịch và chỉn chu.\nThông tin sản phẩm\n* Mã sản phẩm: RCL8JYPZ0244900\n* Mã tham chiếu: 809066728\n* Phom dáng: Regular Fit\n* Kiểu cổ: Cổ nhọn (Point Collar)\n* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)\n* Đường may viền: 3 mm\n* Chiều cao cổ áo: 4 cm\n* Độ dài đầu cổ: 8 cm\n* Độ rộng cổ: 12,5 cm (đo trên size 50)\nChất liệu: 100% Cotton\nXuất xứ: Việt Nam',3900000,1,1,4,'2026-12-03 15:27:43.530674','2026-12-03 15:27:43.530690',3,'','RCL8JYPZ0244900','shirt','39:1, 40:2, 41:1, 42:1'),
(29,'Áo Sơ Mi Nam Formal Essential Cotton Màu Trắng Cao Cấp','so-mi-formal-trang','Áo sơ mi formal Essential màu trắng được may từ chất liệu cotton poplin cao cấp, thiết kế cổ nhọn (Point Collar) kết hợp cổ tay bo tròn (Rounded Cuffs). Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da, phù hợp với phong cách thanh lịch và chỉn chu.\nThông tin sản phẩm\n* Mã sản phẩm: RCL8JSPZ0249000\n* Mã tham chiếu: 809013906\n* Phom dáng: Regular Fit\n* Kiểu cổ: Cổ nhọn (Point Collar)\n* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)\n* Đường may viền: 3 mm\n* Chiều cao cổ áo: 4 cm\n* Độ dài đầu cổ: 8 cm\n* Độ rộng cổ: 12,5 cm (đo trên size 50)\nChất liệu: 100% Cotton\nXuất xứ: Việt Nam',3600000,1,1,5,'2026-12-03 15:27:43.536338','2026-12-03 15:27:43.536355',3,'','RCL8JSPZ0249000','shirt','39:1, 40:2, 41:1, 42:1'),
(30,'Áo Sơ Mi Nam Formal Essential Cotton Màu Xanh Navy Cao Cấp','so-mi-xanh-navy','Áo sơ mi formal Essential màu xanh navy được may từ chất liệu cotton poplin cao cấp, thiết kế cổ nhọn (Point Collar) kết hợp cổ tay bo tròn (Rounded Cuffs). Phom dáng Regular Fit mang đến cảm giác mềm mại, thoáng mát và nhẹ nhàng trên da, phù hợp với phong cách thanh lịch và chỉn chu.\nThông tin sản phẩm\n* Mã sản phẩm: RCL8IQPZ0244100\n* Mã tham chiếu: 808812281\n* Phom dáng: Regular Fit\n* Kiểu cổ: Cổ nhọn (Point Collar)\n* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)\n* Đường may viền: 3 mm\n* Chiều cao cổ áo: 4 cm\n* Độ dài đầu cổ: 8 cm\n* Độ rộng cổ: 12,5 cm (đo trên size 50)\nChất liệu: 100% Cotton\nXuất xứ: Việt Nam',3900000,1,1,6,'2026-12-03 15:27:43.540026','2026-12-03 15:27:43.540068',3,'','RCL8IQPZ0244100','shirt','39:1, 40:1, 41:2'),
(31,'Áo Sơ Mi Nam Formal Cotton Chambray Màu Hồng Nhạt','so-mi-chambray-hong-nhat','Áo sơ mi formal màu hồng nhạt được may từ chất liệu cotton chambray 100%, thiết kế cổ Spread Collar, cổ tay Mitered Cuffs và hàng khuy xà cừ cao cấp. Thiết kế không có nẹp khuy phía trước, mang đến vẻ ngoài tối giản, thanh lịch và tinh tế. Phom dáng Fitted ôm vừa vặn cơ thể, đặc biệt phù hợp khi kết hợp cùng cà vạt.\nThông tin sản phẩm\n* Mã sản phẩm: RCH10MPB05C5800\n* Mã tham chiếu: 813293684\n* Phom dáng: Fitted\n* Kiểu cổ: Cổ Spread Collar\n* Kiểu cổ tay: Cổ tay Mitered Cuffs\n* Thiết kế: Không có nẹp khuy phía trước\n* Chiều cao cổ áo: 3,4 cm\n* Độ dài đầu cổ: 8,2 cm\n* Độ rộng cổ: 14 cm (đo trên size 50)\nChất liệu: 100% Cotton\nXuất xứ: Việt Nam',4200000,1,1,7,'2026-12-03 15:27:43.544340','2026-12-03 15:27:43.544357',3,'','RCH10MPB05C5800','shirt','39:1, 40:2, 41:1'),
(32,'Áo Sơ Mi Nam Formal Essential Cotton Màu Xanh Navy Dáng Slim Fit','so-mi-formal-navy-slim-fit','Áo sơ mi formal Essential màu xanh navy được may từ chất liệu cotton 100% cao cấp, sử dụng nguồn bông có chứng nhận đáp ứng các tiêu chuẩn cao hơn về môi trường và trách nhiệm xã hội. Thiết kế cổ Spread Collar, cổ tay Mitered Cuffs cùng hàng khuy xà cừ sang trọng. Không có nẹp khuy phía trước, tạo vẻ ngoài tối giản và tinh tế. Phom dáng Slim Fit thanh lịch, đặc biệt phù hợp khi kết hợp cùng cà vạt.\nThông tin sản phẩm\n* Mã sản phẩm: RCH10MPB05C4800\n* Mã tham chiếu: 813293689\n* Phom dáng: Slim Fit\n* Kiểu cổ: Spread Collar\n* Kiểu cổ tay: Mitered Cuffs\n* Thiết kế: Không có nẹp khuy phía trước\n* Đường may viền: 3 mm\n* Chiều cao cổ áo: 3,4 cm\n* Độ dài đầu cổ: 8,2 cm\n* Độ rộng cổ: 14 cm (đo trên size 50)\nChất liệu: 100% Cotton\nXuất xứ: Việt Nam',4200000,1,1,8,'2026-12-03 15:27:43.548963','2026-12-03 15:27:43.548980',3,'','RCH10MPB05C4800','shirt','39:1, 40:1, 41:1, 42:1'),
(33,'Áo Sơ Mi Nam Formal Cotton Màu Xanh Nhạt Cao Cấp','so-mi-fil-a-fil-xanh-nhat','Áo sơ mi formal màu xanh nhạt được may từ chất liệu cotton Fil-à-Fil cao cấp, với kỹ thuật dệt đan xen các sợi chỉ khác màu, tạo nên bề mặt vải có kết cấu tinh tế và chiều sâu màu sắc độc đáo. Mang đậm tinh thần thanh lịch hiện đại của Brioni, thiết kế dễ dàng kết hợp trong nhiều dịp từ ban ngày đến buổi tối, góp phần hoàn thiện phong cách thời trang trang trọng và sang trọng.\nThông tin sản phẩm\n* Mã sản phẩm: RCB10LOD04P4800\n* Mã tham chiếu: 813905747\n* Phom dáng: Regular Fit\n* Kiểu cổ tay: Cổ tay bo tròn (Rounded Cuffs)\n* Khuy áo: Khuy xà cừ (Mother of Pearl)\n* Thiết kế: Không có nẹp khuy phía trước\n* Chiều cao cổ áo: 3,8 cm\n* Độ dài đầu cổ: 8,5 cm\n* Độ rộng cổ: 14,8 cm (đo trên size 50)\nChất liệu: 100% Cotton\nXuất xứ: Việt Nam',4500000,1,1,9,'2026-12-03 15:27:43.553220','2026-12-03 15:27:43.553237',3,'','RCB10LOD04P4800','shirt','40:2, 41:1, 42:1'),
(34,'Quần Âu Nam Tigullio Chất Liệu Len Màu Taupe','quan-au-tigullio-taupe','Quần âu Tigullio màu taupe được may từ chất liệu len 100% cao cấp, sở hữu phom dáng Regular Fit thoải mái và thanh lịch. Thiết kế gồm hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa quần. Với kiểu dáng linh hoạt, sản phẩm dễ dàng kết hợp cùng giày Derby, Loafer hoặc sneaker, tạo nên phong cách lịch lãm và hiện đại.\nThông tin sản phẩm\n* Mã sản phẩm: RPC60NOCA619696\n* Mã tham chiếu: 814102603\n* Phom dáng: Regular Fit\n* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài\n* Đỉa quần: Có\n* Vòng eo: 44 cm\n* Rộng ống quần: 20 cm (đo trên size 50)\nChất liệu: 100% Wool (len)\nXuất xứ: Việt Nam',4900000,1,1,0,'2026-12-03 15:27:43.557220','2026-12-03 15:27:43.557236',5,'','RPC60NOCA619696','trousers','48:1, 50:2, 52:1'),
(35,'Quần Âu Nam Tigullio Len Màu Xanh Navy','quan-au-tigullio-navy','Quần âu Tigullio màu xanh navy được may từ chất liệu len 100% cao cấp, sở hữu phom dáng Regular Fit thoải mái và thanh lịch. Thiết kế gồm hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa quần. Với kiểu dáng linh hoạt, sản phẩm dễ dàng kết hợp cùng giày Derby, Loafer hoặc sneaker, mang đến phong cách lịch lãm và hiện đại.\nThông tin sản phẩm\n* Mã sản phẩm: RPC60NOCA614100\n* Mã tham chiếu: 814102455\n* Phom dáng: Regular Fit\n* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài\n* Đỉa quần: Có\n* Vòng eo: 44 cm\n* Rộng ống quần: 20 cm (đo trên size 50)\nChất liệu: 100% Wool (len)\nXuất xứ: Việt Nam',4900000,1,1,1,'2026-12-03 15:27:43.561948','2026-12-03 15:27:43.561965',5,'','RPC60NOCA614100','trousers','48:1, 50:1, 52:2'),
(36,'Quần Âu Nam Elba Cotton Sea Island Và Len Màu Trắng Ngà','quan-au-elba-trang-nga','Quần âu Elba màu trắng ngà được kết hợp từ chất liệu 52% Cotton Sea Island và 48% len cao cấp, mang đến sự cân bằng giữa vẻ thanh lịch và cảm giác thoải mái khi mặc. Sở hữu phom dáng Relaxed Fit với thiết kế cạp quần mở rộng, khuy cài, khóa kéo và móc kim loại phía trước. Hai ly quần mở tạo độ rủ tự nhiên, kết hợp cùng hệ thống túi được hoàn thiện tỉ mỉ, phù hợp với nhiều dịp từ trang trọng đến thường ngày.\nSea Island là một trong những loại cotton cao cấp và quý hiếm nhất thế giới, được trồng với số lượng giới hạn tại vùng Caribe. Sợi bông dài đặc trưng giúp tạo nên chất vải bền chắc, mềm mượt như lụa và mang lại cảm giác êm ái trên da.\nThông tin sản phẩm\n* Mã sản phẩm: RP3I0LPC0249100\n* Mã tham chiếu: 813743308\n* Phom dáng: Relaxed Fit\n* Cạp quần: Cạp mở rộng, khuy cài và đầu cạp vát\n* Khóa quần: Khóa kéo kết hợp móc kim loại phía trước\n* Ly quần: Hai ly mở\n* Túi trước: Hai túi xéo, chi tiết đường may nổi\n* Túi sau: Hai túi viền có khuy cài\n* Đỉa quần: Có\n* Vòng eo: 45 cm\n* Rộng ống quần: 21 cm (đo trên size 50)\nChất liệu: 52% Cotton Sea Island, 48% Wool (len)\nXuất xứ: Việt Nam',5900000,1,1,2,'2026-12-03 15:27:43.566240','2026-12-03 15:27:43.566257',5,'','RP3I0LPC0249100','trousers','48:1, 50:1, 52:1'),
(37,'Quần Âu Nam Tigullio Len Super 130\'s Sharkskin Màu Taupe','quan-au-tigullio-sharkskin-taupe','Quần âu Tigullio màu taupe được may từ chất liệu len Super 130\'s Sharkskin 100% cao cấp, sở hữu bề mặt vải với hiệu ứng dệt đan xen tinh tế, tạo chiều sâu màu sắc và vẻ ngoài sang trọng. Phom dáng Regular Fit mang đến sự thoải mái và thanh lịch. Thiết kế gồm hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa quần. Dễ dàng kết hợp cùng giày Derby, Loafer hoặc sneaker để hoàn thiện phong cách lịch lãm, hiện đại.\nThông tin sản phẩm\n* Mã sản phẩm: RPC60NO4A7R9700\n* Mã tham chiếu: 813742134\n* Phom dáng: Regular Fit\n* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài\n* Đỉa quần: Có\n* Vòng eo: 44 cm\n* Rộng ống quần: 20 cm (đo trên size 50)\nChất liệu: 100% Wool Super 130\'s (len cao cấp)\nXuất xứ: Việt Nam',5200000,1,1,3,'2026-12-03 15:27:43.569216','2026-12-03 15:27:43.569236',5,'','RPC60NO4A7R9700','trousers','48:1, 50:2, 52:1'),
(38,'Quần Âu Nam Tigullio Len Gabardine Mélange Màu Taupe Dáng Regular Fit','quan-au-tigullio-gabardine-taupe','Quần âu Tigullio màu taupe được may từ chất liệu len Gabardine Mélange 100%, sở hữu bề mặt vải với hiệu ứng pha trộn sắc độ tinh tế. Thiết kế mang phong cách cổ điển với phần cạp quần hơi cao, kết hợp phom dáng Regular Fit tạo cảm giác thoải mái và thanh lịch. Quần được hoàn thiện với hai túi bên, hai túi sau dạng túi viền có khuy cài và đỉa quần, phù hợp với phong cách thời trang công sở và trang trọng.\nThông tin sản phẩm\n* Mã sản phẩm: RPC60LOEA369500\n* Mã tham chiếu: 814328160\n* Phom dáng: Regular Fit\n* Thiết kế: Cạp quần hơi cao, hai túi bên, hai túi sau dạng túi viền có khuy cài\n* Đỉa quần: Có\n* Vòng eo: 44 cm\n* Rộng ống quần: 20 cm (đo trên size 50)\nChất liệu: 100% Wool (len)\nXuất xứ: Việt Nam',4900000,1,1,4,'2026-12-03 15:27:43.572109','2026-12-03 15:27:43.572126',5,'','RPC60LOEA369500','trousers','46:1, 48:1, 50:1, 52:1'),
(39,'Quần Âu Nam Tigullio Vải Zefiro Màu Xanh Royal Blue Dáng Regular Fit','quan-au-tigullio-zefiro-royal-blue','Quần âu Tigullio màu xanh Royal Blue được may từ chất liệu vải Zefiro độc quyền, kết hợp giữa lụa, cashmere và lanh, mang đến kết cấu vải nhẹ nhàng cùng bề mặt dệt có độ sần tự nhiên. Thiết kế nổi bật với sự kết hợp giữa vẻ thanh lịch và tính ứng dụng, dễ dàng phối cùng giày Loafer, sneaker hoặc Derby để tạo nên phong cách tinh tế, hiện đại.\nZefiro được đặt theo tên vị thần gió Tây trong thần thoại Hy Lạp, đại diện cho sự nhẹ nhàng và thanh thoát. Chất vải là sự kết hợp của các sợi tự nhiên cao cấp với những biến đổi kết cấu tinh tế, tạo nên nét đặc trưng riêng. Phiên bản Zefiro Tech được xử lý hoàn thiện đặc biệt nhằm tăng khả năng chống thấm nước và độ bền, đồng thời duy trì vẻ thanh lịch vốn có.\nThông tin sản phẩm\n* Mã sản phẩm: RPC60MOA4784300\n* Mã tham chiếu: 813306605\n* Phom dáng: Regular Fit\n* Thiết kế: Hai túi bên, hai túi sau dạng túi viền có khuy cài\n* Đỉa quần: Có\n* Vòng eo: 44 cm\n* Rộng ống quần: 20 cm (đo trên size 50)\nChất liệu: 49% Silk (lụa), 34% Cashmere, 17% Linen (lanh)\nXuất xứ: Việt Nam',7900000,1,1,5,'2026-12-03 15:27:43.574886','2026-12-03 15:27:43.574901',5,'','RPC60MOA4784300','trousers','48:1, 50:1, 52:1'),
(40,'Quần Âu Nam Tigullio Len Màu Tím Đậm Dáng Regular Fit','quan-au-tigullio-tim-dam','Quần âu Tigullio màu tím đậm được may từ chất liệu len 100%, sở hữu phom dáng Regular Fit cùng thiết kế mặt trước phẳng, không ly, mang đến vẻ ngoài chỉn chu và thanh lịch. Phần cạp quần được thiết kế với đai điều chỉnh hai bên, kết hợp đỉa quần giúp linh hoạt khi mặc. Hai túi bên, một túi phụ có khuy cài và hai túi sau dạng túi viền hoàn thiện tổng thể thiết kế cổ điển, tinh tế.\nThông tin sản phẩm\n* Mã sản phẩm: RPC60MODA615100\n* Mã tham chiếu: 814328166\n* Phom dáng: Regular Fit\n* Thiết kế: Mặt trước phẳng, không ly\n* Cạp quần: Đai điều chỉnh hai bên\n* Túi trước: Hai túi bên và một túi phụ có khuy cài\n* Túi sau: Hai túi dạng túi viền\n* Đỉa quần: Có\n* Vòng eo: 44 cm\n* Rộng ống quần: 20 cm (đo trên size 50)\nChất liệu: 100% Wool (len)\nXuất xứ: Việt Nam',4900000,1,1,6,'2026-12-03 15:27:43.579419','2026-12-03 15:27:43.579435',5,'','RPC60MODA615100','trousers','48:1, 50:2, 52:1'),
(41,'Quần Âu Nam Elba Vải Zefiro Màu Xanh Petroleum Dáng Tailored Fit','quan-au-elba-zefiro-petroleum','Quần âu Elba màu xanh Petroleum được may từ chất liệu vải Zefiro độc quyền, kết hợp giữa lụa, cashmere và lanh, mang đến kết cấu vải nhẹ nhàng với bề mặt dệt sần tự nhiên. Thiết kế phom dáng Tailored Fit với một ly quần, đỉa quần và khuy cài phía trước. Dáng ống suông kết hợp cùng túi sau dạng túi viền có khuy cài, tạo nên vẻ ngoài gọn gàng, thanh lịch và hiện đại.\nZefiro được đặt theo tên vị thần gió Tây trong thần thoại Hy Lạp, nổi bật với sự nhẹ nhàng và thanh thoát. Chất liệu là sự kết hợp độc quyền giữa các sợi lụa, cashmere và lanh, tạo nên bề mặt vải có kết cấu sần đặc trưng với những biến đổi tự nhiên tinh tế, góp phần tôn lên phong cách thời trang trang trọng và hiện đại.\nThông tin sản phẩm\n* Mã sản phẩm: RP3I0LOA4784646\n* Mã tham chiếu: 814295483\n* Phom dáng: Tailored Fit\n* Kiểu ống: Ống suông (Straight-leg)\n* Ly quần: Một ly\n* Cạp quần: Có đỉa quần, khuy cài phía trước\n* Túi sau: Túi viền có khuy cài\nChất liệu: 49% Silk (lụa), 34% Cashmere, 17% Linen (lanh)\nXuất xứ: Việt Nam',8200000,1,1,7,'2026-12-03 15:27:43.582748','2026-12-03 15:27:43.582764',5,'','RP3I0LOA4784646','trousers','48:1, 50:1, 52:1'),
(42,'Quần Âu Nam Elba Vải Zefiro Màu Taupe Dáng Relaxed Fit','quan-au-elba-zefiro-taupe','Quần âu Elba màu taupe được may từ chất liệu vải Zefiro độc quyền, kết hợp giữa lụa, cashmere và lanh, mang đến kết cấu vải nhẹ nhàng với bề mặt dệt sần tự nhiên. Thiết kế phom dáng Relaxed Fit với hai ly quần, hai túi xéo bên, hai túi sau dạng túi viền có khuy cài và đỉa quần. Sự kết hợp giữa kiểu dáng trang trọng và tính ứng dụng giúp sản phẩm phù hợp với nhiều dịp khác nhau.\nZefiro được đặt theo tên vị thần gió Tây trong thần thoại Hy Lạp, nổi bật với đặc tính nhẹ nhàng và thanh thoát. Chất liệu là sự kết hợp độc quyền giữa lụa, cashmere và lanh, tạo nên bề mặt vải có kết cấu sần đặc trưng với những biến đổi tự nhiên tinh tế, góp phần tạo nên phong cách thanh lịch và hiện đại.\nThông tin sản phẩm\n* Mã sản phẩm: RP3I0LOA4782900\n* Mã tham chiếu: 814122090\n* Phom dáng: Relaxed Fit\n* Ly quần: Hai ly\n* Túi trước: Hai túi xéo bên\n* Túi sau: Hai túi viền có khuy cài\n* Đỉa quần: Có\n* Vòng eo: 45 cm\n* Rộng ống quần: 21 cm (đo trên size 50)\nChất liệu: 49% Silk (lụa), 34% Cashmere, 17% Linen (lanh)\nXuất xứ: Việt Nam',8200000,1,1,8,'2026-12-03 15:27:43.587316','2026-12-03 15:27:43.587334',5,'','RP3I0LOA4782900','trousers','48:1, 50:2, 52:1'),
(43,'Quần Âu Nam Elba Bằng Len Iride Màu Xanh Thép','quan-au-elba-iride-xanh-thep','Quần âu nam Elba bằng len Iride màu xanh thép, phom dáng relaxed fit thoải mái. Thiết kế cạp nối dài với khuy cài, khóa kéo phía trước và hai ly đôi tạo độ rủ tự nhiên. Hai túi xéo bên hông cùng đỉa thắt lưng hoàn thiện kiểu dáng. Chất vải có sự kết hợp tinh tế giữa các sợi len khác màu, tạo hiệu ứng sắc độ thay đổi nhẹ theo ánh sáng. Dễ dàng kết hợp cùng áo khoác may đo hoặc áo len.\nThông tin sản phẩm\n* Mã sản phẩm: RP3I0LOAA1F4545\n* Mã tham chiếu: 814121765\n* Phom dáng: Relaxed fit\n* Thiết kế: Hai ly đôi\n* Cạp quần: Cạp nối dài, khuy cài\n* Chiều rộng cạp: 45 cm\n* Ống quần: 21 cm (đo trên size 50)\n* Nguồn gốc len: 100% len từ các nguồn được xác minh, đáp ứng tiêu chuẩn môi trường và xã hội cao hơn.\nChất liệu: 100% len\nXuất xứ: Việt Nam',6900000,1,1,9,'2026-12-03 15:27:43.591416','2026-12-03 15:27:43.591432',5,'','RP3I0LOAA1F4545','trousers','48:1, 50:1, 52:1'),
(44,'Cà Vạt Lụa Xếp Ly Màu Xám Chì Và Hồng','ca-vat-lua-xep-ly-xam-hong','Cà vạt được chế tác từ chất liệu lụa 100%, nổi bật với thiết kế xếp ly xen kẽ, tạo hiệu ứng kết cấu tinh tế và làm nổi bật sự tương phản giữa hai gam màu xám chì và hồng. Sản phẩm dễ dàng kết hợp cùng áo sơ mi và áo khoác vest, mang đến phong cách thanh lịch, hiện đại và đầy cuốn hút.\nThông tin sản phẩm\n* Mã sản phẩm: OY1D00OD4175814\n* Mã tham chiếu: 813950193\n* Thiết kế: Xếp ly xen kẽ\n* Kích thước: 8 × 150 cm\nChất liệu: 100% Silk (lụa)\nXuất xứ: Việt Nam',2900000,1,1,0,'2026-12-03 15:27:43.594324','2026-12-03 15:27:43.594341',6,'','OY1D00OD4175814','one_size','4'),
(45,'Cà Vạt Lụa Xếp Ly Màu Xanh Ngọc Và Xanh Navy','ca-vat-lua-xep-ly-xanh-ngoc-navy','Cà vạt được chế tác từ chất liệu lụa 100%, nổi bật với thiết kế xếp ly xen kẽ, tạo hiệu ứng kết cấu tinh tế và làm nổi bật sự kết hợp hài hòa giữa hai gam màu xanh ngọc và xanh navy. Sản phẩm dễ dàng kết hợp cùng áo sơ mi và áo khoác vest, mang đến phong cách thanh lịch, hiện đại và đầy cuốn hút.\nThông tin sản phẩm\n* Mã sản phẩm: OY1D00OD4174641\n* Mã tham chiếu: 813950192\n* Thiết kế: Xếp ly xen kẽ\n* Kích thước: 8 × 150 cm\nChất liệu: 100% Silk (lụa)\nXuất xứ: Việt Nam',2900000,1,1,1,'2026-12-03 15:27:43.598990','2026-12-03 15:27:43.599010',6,'','OY1D00OD4174641','one_size','3'),
(46,'Cà Vạt Lụa Dệt Kim Tricot Màu Nâu','ca-vat-tricot-nau','Cà vạt được chế tác từ chất liệu lụa 100% với kỹ thuật dệt kim Tricot truyền thống bằng máy dệt dạng ống, giúp sợi lụa giữ được độ mềm mại vượt trội và màu sắc sống động. Ra đời từ những năm 1950, cà vạt Tricot từng là phụ kiện đặc trưng dành cho số ít người yêu thích phong cách khác biệt. Với thiết kế độc đáo và tính linh hoạt cao, sản phẩm mang đến điểm nhấn mới lạ, giúp hoàn thiện phong cách thời trang thanh lịch và cá tính.\nThông tin sản phẩm\n* Mã sản phẩm: O90A00PD40I2000\n* Mã tham chiếu: 814127220\n* Thiết kế: Đầu cà vạt nhọn (Pointed Blade)\n* Kích thước: 7 × 150 cm\nChất liệu: 100% Silk (lụa)\nXuất xứ: Việt Nam',2600000,1,1,2,'2026-12-03 15:27:43.605189','2026-12-03 15:27:43.605211',6,'','O90A00PD40I2000','one_size','3'),
(47,'Cà Vạt Lụa Dệt Kim Tricot Màu Xanh Navy','ca-vat-tricot-navy','Cà vạt được chế tác từ chất liệu lụa 100% với kỹ thuật dệt kim Tricot truyền thống bằng máy dệt dạng ống, giúp sợi lụa duy trì độ mềm mại vượt trội và màu sắc sống động. Ra đời từ những năm 1950, cà vạt Tricot từng là phụ kiện mang dấu ấn riêng của những người yêu thích phong cách khác biệt. Với thiết kế độc đáo và tính linh hoạt cao, sản phẩm tạo điểm nhấn mới lạ, góp phần hoàn thiện phong cách thanh lịch và hiện đại.\nThông tin sản phẩm\n* Mã sản phẩm: O90A00PD40I4000\n* Mã tham chiếu: 814127221\n* Thiết kế: Đầu cà vạt nhọn (Pointed Blade)\n* Kích thước: 7 × 150 cm\nChất liệu: 100% Silk (lụa)\nXuất xứ: Việt Nam',2600000,1,1,3,'2026-12-03 15:27:43.612748','2026-12-03 15:27:43.612764',6,'','O90A00PD40I4000','one_size','4'),
(48,'Cà Vạt Lụa Dệt Kim Tricot Màu Xanh Thép (Steel Blue)','ca-vat-tricot-xanh-thep','Cà vạt dệt kim lụa màu xanh thép. Chất liệu dệt kim cổ điển được sản xuất bằng máy dệt ống, giúp sợi tơ tằm giữ được độ mềm mại vượt trội và màu sắc sống động. Cà vạt dệt kim xuất hiện từ những năm 1950 và từng là dấu ấn phong cách riêng của số ít người. Được xem là phụ kiện mang phong cách khác biệt, mẫu cà vạt này mang đến tính linh hoạt trong cách phối đồ cùng nét độc đáo riêng.\nThông tin sản phẩm\n* Mã sản phẩm: O90A00PD40I4800\n* Mã tham chiếu: 814127222\n* Thiết kế: Đầu cà vạt nhọn (Pointed Blade)\n* Kích thước: 7 × 150 cm\nChất liệu: 100% Silk (lụa)\nXuất xứ: Việt Nam',2600000,1,1,4,'2026-12-03 15:27:43.620136','2026-12-03 15:27:43.620151',6,'','O90A00PD40I4800','one_size','2'),
(49,'Khăn Cài Túi Áo Vest Nam Màu Nâu Xám Dệt Kim','khan-cai-tui-det-kim-nau-xam','Khăn cài túi áo vest dệt kim phối màu nâu và xám đậm, được làm từ chất liệu cashmere và lụa. Lấy cảm hứng từ những mẫu cà vạt trứ danh của thương hiệu, chiếc khăn sở hữu kết cấu đặc biệt được tạo nên bằng máy dệt ống, giúp các sợi tơ tằm duy trì độ mềm mại vượt trội và màu sắc sống động. Được xem là phụ kiện mang phong cách khác biệt, sản phẩm tạo điểm nhấn độc đáo và hiện đại cho những bộ suit hoặc áo khoác trang trọng.\nThông tin sản phẩm\n* Mã sản phẩm: O71B00PD40J2011\n* Mã tham chiếu: 814121563\n* Kiểu dệt: Dệt kim\n* Kích thước: 33 × 33 cm\nChất liệu: 100% lụa\nXuất xứ: Việt Nam',1900000,1,1,5,'2026-12-03 15:27:43.628585','2026-12-03 15:27:43.628601',6,'pocket','O71B00PD40J2011','one_size','3'),
(50,'Khăn Cài Túi Áo Vest Nam Dệt Kim Màu Xanh Navy Và Xám','khan-cai-tui-det-kim-navy-xam','Khăn cài túi áo vest nam dệt kim phối màu xanh navy và xám. Lấy cảm hứng từ những mẫu cà vạt đặc trưng của thương hiệu, khăn có kết cấu dệt ống độc đáo, mang lại độ mềm mại và màu sắc sống động. Phụ kiện tạo điểm nhấn hiện đại, khác biệt cho bộ suit hoặc áo khoác trang trọng.\nThông tin sản phẩm\n* Mã sản phẩm: O71B00PD40J4114\n* Mã tham chiếu: 814121564\n* Kiểu dệt: Dệt kim\n* Kích thước: 33 × 33 cm\nChất liệu: 100% lụa\nXuất xứ: Việt Nam',1900000,1,1,6,'2026-12-03 15:27:43.634582','2026-12-03 15:27:43.634605',6,'pocket','O71B00PD40J4114','one_size','3'),
(51,'Thắt Lưng Nam Da Bê Vân Hạt Màu Nâu','that-lung-da-be-van-hat-nau','Thắt lưng nam da bê vân hạt màu nâu, nổi bật với khóa lục giác phủ palladium và khắc logo Brioni. Bề mặt khóa không chứa niken, được xử lý chống trầy xước. Thiết kế dễ dàng kết hợp cùng quần âu hoặc quần denim, tạo điểm nhấn tinh tế cho trang phục hằng ngày.\nThông tin sản phẩm\n* Mã sản phẩm: OBMM0LOE7352000\n* Mã tham chiếu: 814331831\n* Chất liệu: Da bê vân hạt\n* Mặt trong: Da bê\n* Khóa: Khóa lục giác phủ palladium\n* Chi tiết: Logo Brioni khắc trên khóa\n* Đặc điểm: Không chứa niken, chống trầy xước\nThành phần: 100% da\nXuất xứ: Việt Nam',3500000,1,1,7,'2026-12-03 15:27:43.640463','2026-12-03 15:27:43.640481',6,'leather','OBMM0LOE7352000','one_size','3'),
(52,'Thắt Lưng Nam Da Bê Vân Hạt Màu Đen','that-lung-da-be-van-hat-den','Thắt lưng nam da bê vân hạt màu đen, thiết kế khóa lục giác hiện đại, kết hợp đầu dây nhọn tạo điểm nhấn tinh tế.\nThông tin sản phẩm\n* Mã sản phẩm: OBMM0LOE7351000\n* Mã tham chiếu: 814318927\n* Kiểu khóa: Khóa lục giác\n* Đầu dây: Dạng nhọn\n* Bề mặt: Vân hạt\nChất liệu: 100% da\nXuất xứ: Việt Nam',3500000,1,1,8,'2026-12-03 15:27:43.647567','2026-12-03 15:27:43.647590',6,'leather','OBMM0LOE7351000','one_size','4'),
(53,'Thắt Lưng Nam Da Nubuck Đục Lỗ Màu Be','that-lung-nubuck-duc-lo-be','Thắt lưng nam làm từ da bê nubuck màu be, bề mặt đục lỗ li ti tạo kết cấu độc đáo. Thiết kế khóa bo góc phủ palladium sáng bóng, kết hợp chi tiết logo chữ B trên chốt khóa. Phù hợp phối cùng trang phục công sở và thường ngày.\nThông tin sản phẩm\n* Mã sản phẩm: OBLS0LPD7319600\n* Mã tham chiếu: 814119612\n* Bề mặt: Da đục lỗ li ti\n* Khóa: Phủ palladium sáng bóng, bo góc tròn\n* Chi tiết: Logo chữ B\n* Chiều rộng: 35 mm\nChất liệu: 100% da\nXuất xứ: Việt Nam',3200000,1,1,9,'2026-12-03 15:27:43.653700','2026-12-03 15:27:43.653718',6,'leather','OBLS0LPD7319600','one_size','3'),
(54,'Thắt Lưng Nam Da Nubuck Đục Lỗ Màu Xanh Midnight','that-lung-nubuck-duc-lo-midnight','Thắt lưng nam làm từ da bê nubuck màu xanh midnight, bề mặt đục lỗ li ti tạo điểm nhấn hiện đại. Thiết kế khóa bo góc phủ palladium sáng bóng, kết hợp chi tiết logo chữ B trên chốt khóa. Dễ dàng kết hợp cùng trang phục công sở và thường ngày.\nThông tin sản phẩm\n* Mã sản phẩm: OBLS0LPD7314000\n* Mã tham chiếu: 814121748\n* Bề mặt: Da đục lỗ li ti\n* Khóa: Phủ palladium sáng bóng, bo góc tròn\n* Chi tiết: Logo chữ B\n* Chiều rộng: 35 mm\nChất liệu: 100% da\nXuất xứ: Việt Nam',3200000,1,1,10,'2026-12-03 15:27:43.662405','2026-12-03 15:27:43.662427',6,'leather','OBLS0LPD7314000','one_size','3'),
(55,'Thắt Lưng Nam Da Nubuck Đục Lỗ Màu Nâu','that-lung-nubuck-duc-lo-nau','Thắt lưng nam làm từ da bê nubuck màu nâu, bề mặt đục lỗ li ti tạo kết cấu khác biệt. Thiết kế khóa bo góc phủ palladium sáng bóng, kết hợp chi tiết logo chữ B trên chốt khóa. Phù hợp với cả trang phục thanh lịch và thường ngày.\nThông tin sản phẩm\n* Mã sản phẩm: OBLS0LPD7312000\n* Mã tham chiếu: 814121394\n* Bề mặt: Da đục lỗ li ti\n* Khóa: Phủ palladium sáng bóng, bo góc tròn\n* Chi tiết: Logo chữ B\n* Chiều rộng: 35 mm\nChất liệu: 100% da\nXuất xứ: Việt Nam',3200000,1,1,11,'2026-12-03 15:27:43.673547','2026-12-03 15:27:43.673565',6,'leather','OBLS0LPD7312000','one_size','2'),
(56,'Kính Mát Nam Gọng Titan Hai Cầu','kinh-mat-titan-hai-cau-vuong','Kính mát nam dáng vuông gọng titan hai cầu, sản xuất tại Nhật Bản. Thiết kế khung titan nguyên bản với tròng kính màu đen, kết hợp logo Brioni trên tròng kính và càng kính. Kiểu dáng nhẹ, mang phong cách hiện đại.\nThông tin sản phẩm\n* Mã sản phẩm: ODE400P3ZAF8111\n* Mã tham chiếu: 809646986\n* Chi tiết: Logo Brioni trên tròng kính và càng kính\nThành phần: 100% sợi tổng hợp khác\nXuất xứ: Nhật Bản',9800000,1,1,12,'2026-12-03 15:27:43.680530','2026-12-03 15:27:43.680548',6,'glasses','ODE400P3ZAF8111','one_size','2'),
(57,'Kính Mát Nam Gọng Titan Hai Cầu Phối Màu Vàng Và Xám Đậm','kinh-mat-titan-phi-cong-vang','Kính mát nam dáng phi công gọng titan màu vàng, tròng kính xám đậm. Thiết kế khung bát giác với cầu kính đôi, điểm nhấn họa tiết sọc đặc trưng của thương hiệu trên viền và cầu kính. Logo Brioni được khắc tinh tế trên càng kính.\nThông tin sản phẩm\n* Mã sản phẩm: 702445I3B008012\n* Mã tham chiếu: 810569987\n* Chất liệu tròng kính: Nylon\n* Khung kính: 100% titan\n* Chi tiết: Logo chữ B ở đuôi càng kính, logo Brioni khắc trên càng kính\n* Kiểu dáng: Gọng bát giác\n* Tương thích với tròng kính cận\n* Kích thước: 56',9800000,1,1,13,'2026-12-03 15:27:43.684107','2026-12-03 15:27:43.684124',6,'glasses','702445I3B008012','one_size','2');
/*!40000 ALTER TABLE `catalog_product` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `catalog_productcolor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `catalog_productcolor` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(60) NOT NULL,
  `hex` varchar(7) NOT NULL,
  `group` varchar(30) NOT NULL,
  `sort_order` int(10) unsigned NOT NULL CHECK (`sort_order` >= 0),
  `product_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `catalog_productcolor_product_id_e7f72abd_fk_catalog_product_id` (`product_id`),
  CONSTRAINT `catalog_productcolor_product_id_e7f72abd_fk_catalog_product_id` FOREIGN KEY (`product_id`) REFERENCES `catalog_product` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=84 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `catalog_productcolor` WRITE;
/*!40000 ALTER TABLE `catalog_productcolor` DISABLE KEYS */;
INSERT INTO `catalog_productcolor` VALUES
(1,'Tím đậm','#4a2c33','Tím',0,1),
(2,'Nâu sọc','#6b5848','Nâu',0,2),
(3,'Xanh midnight','#262a48','Xanh dương',0,3),
(4,'Be','#807158','Nâu',0,4),
(5,'Nâu đậm','#3c302d','Nâu',0,5),
(6,'Xám','#5a595a','Xám',0,6),
(7,'Xám than','#26282c','Đen',0,7),
(8,'Xanh midnight','#1c1f2e','Xanh dương',0,8),
(9,'Xám kẻ ô','#55574f','Xám',0,9),
(10,'Navy kẻ carô','#262838','Xanh dương',0,10),
(11,'Xanh navy','#1c2233','Xanh dương',0,11),
(12,'Đen','#141414','Đen',0,12),
(13,'Xanh navy','#25335c','Xanh dương',0,13),
(14,'Trắng ngà','#f1ede2','Trắng',0,14),
(15,'Xanh navy','#2c3e5c','Xanh dương',0,15),
(16,'Bordeaux','#4a1820','Tím',0,16),
(17,'Đen','#1b1b1d','Đen',0,17),
(18,'Đen','#111113','Đen',0,18),
(19,'Xanh midnight','#1c2030','Xanh dương',0,19),
(20,'Xanh navy','#262b38','Xanh dương',0,20),
(21,'Nâu','#3b2a24','Nâu',0,21),
(22,'Xanh navy','#24263a','Xanh dương',0,22),
(23,'Xanh navy','#262a3a','Xanh dương',0,23),
(24,'Trắng','#f6f5f1','Trắng',0,24),
(25,'Đen','#151515','Đen',0,25),
(26,'Xanh navy','#1f2638','Xanh dương',1,25),
(27,'Nâu đậm','#3a2a22','Nâu',0,26),
(28,'Nâu đậm','#3b2b28','Nâu',0,27),
(29,'Xanh da trời','#c9d8f0','Xanh dương',0,28),
(30,'Trắng','#f7f7f5','Trắng',0,29),
(31,'Xanh navy','#1f2638','Xanh dương',0,30),
(32,'Đen','#151515','Đen',1,30),
(33,'Hồng nhạt','#e3d3e6','Tím',0,31),
(34,'Xanh navy','#7d84a3','Xanh dương',1,31),
(35,'Xanh navy','#7d84a3','Xanh dương',0,32),
(36,'Hồng nhạt','#e3d3e6','Tím',1,32),
(37,'Xanh nhạt','#5f7fb8','Xanh dương',0,33),
(38,'Taupe','#8a7563','Nâu',0,34),
(39,'Xanh navy','#1d2233','Xanh dương',1,34),
(40,'Xanh navy','#1d2233','Xanh dương',0,35),
(41,'Taupe','#8a7563','Nâu',1,35),
(42,'Trắng ngà','#efeadc','Trắng',0,36),
(43,'Taupe','#8f8274','Nâu',0,37),
(44,'Taupe nhạt','#b3a796','Nâu',0,38),
(45,'Xanh Royal Blue','#2d4373','Xanh dương',0,39),
(46,'Tím đậm','#3e2329','Tím',0,40),
(47,'Xanh Petroleum','#3d7f8a','Xanh dương',0,41),
(48,'Taupe','#8c8578','Nâu',1,41),
(49,'Taupe','#8c8578','Nâu',0,42),
(50,'Xanh Petroleum','#3d7f8a','Xanh dương',1,42),
(51,'Xanh thép','#6d7a8a','Xám',0,43),
(52,'Xám chì và hồng','#6b6577','Tím',0,44),
(53,'Xanh ngọc và xanh navy','#3e6f86','Xanh dương',1,44),
(54,'Xanh ngọc và xanh navy','#3e6f86','Xanh dương',0,45),
(55,'Xám chì và hồng','#6b6577','Tím',1,45),
(56,'Nâu','#3a2a20','Nâu',0,46),
(57,'Xanh navy','#1a1f2e','Xanh dương',1,46),
(58,'Xanh thép','#4b5f78','Xanh dương',2,46),
(59,'Xanh navy','#1a1f2e','Xanh dương',0,47),
(60,'Nâu','#3a2a20','Nâu',1,47),
(61,'Xanh thép','#4b5f78','Xanh dương',2,47),
(62,'Xanh thép','#4b5f78','Xanh dương',0,48),
(63,'Nâu','#3a2a20','Nâu',1,48),
(64,'Xanh navy','#1a1f2e','Xanh dương',2,48),
(65,'Nâu và xám','#4a3a30','Nâu',0,49),
(66,'Xanh navy và xám','#262d3d','Xanh dương',1,49),
(67,'Xanh navy và xám','#262d3d','Xanh dương',0,50),
(68,'Nâu và xám','#4a3a30','Nâu',1,50),
(69,'Nâu','#3b2620','Nâu',0,51),
(70,'Đen','#141414','Đen',1,51),
(71,'Đen','#141414','Đen',0,52),
(72,'Nâu','#3b2620','Nâu',1,52),
(73,'Be','#c19a6b','Nâu',0,53),
(74,'Xanh midnight','#1c2130','Xanh dương',1,53),
(75,'Nâu','#4a2e24','Nâu',2,53),
(76,'Xanh midnight','#1c2130','Xanh dương',0,54),
(77,'Be','#c19a6b','Nâu',1,54),
(78,'Nâu','#4a2e24','Nâu',2,54),
(79,'Nâu','#4a2e24','Nâu',0,55),
(80,'Be','#c19a6b','Nâu',1,55),
(81,'Xanh midnight','#1c2130','Xanh dương',2,55),
(82,'Bạc, tròng đen','#c9c9cc','Xám',0,56),
(83,'Vàng, tròng xám đậm','#d8c58f','Nâu',0,57);
/*!40000 ALTER TABLE `catalog_productcolor` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `catalog_productimage`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `catalog_productimage` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `image` varchar(100) NOT NULL,
  `static_path` varchar(255) NOT NULL,
  `alt` varchar(200) NOT NULL,
  `sort_order` int(10) unsigned NOT NULL CHECK (`sort_order` >= 0),
  `color_id` bigint(20) DEFAULT NULL,
  `product_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `catalog_productimage_color_id_e1ce6a0b_fk_catalog_p` (`color_id`),
  KEY `catalog_productimage_product_id_1f42dd8c_fk_catalog_product_id` (`product_id`),
  CONSTRAINT `catalog_productimage_color_id_e1ce6a0b_fk_catalog_p` FOREIGN KEY (`color_id`) REFERENCES `catalog_productcolor` (`id`),
  CONSTRAINT `catalog_productimage_product_id_1f42dd8c_fk_catalog_product_id` FOREIGN KEY (`product_id`) REFERENCES `catalog_product` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=173 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `catalog_productimage` WRITE;
/*!40000 ALTER TABLE `catalog_productimage` DISABLE KEYS */;
INSERT INTO `catalog_productimage` VALUES
(1,'','images/products/suit-do-ruou-xuong-ca-1.webp','Bộ suit tím đậm vân xương cá, hai khuy',0,1,1),
(2,'','images/products/suit-do-ruou-xuong-ca-2.webp','Cận ve áo và túi ngực của suit tím đậm',1,1,1),
(3,'','images/products/suit-nau-hai-hang-khuy-1.webp','Bộ suit nâu sọc mảnh hai hàng khuy, ve nhọn',0,2,2),
(4,'','images/products/suit-nau-hai-hang-khuy-2.webp','Cận ve nhọn và hàng khuy của suit nâu sọc',1,2,2),
(5,'','images/products/suit-navy-ke-o-chim-1.webp','Bộ suit xanh midnight kẻ Glen Plaid, hai khuy',0,3,3),
(6,'','images/products/suit-navy-ke-o-chim-2.webp','Cận ve áo và túi ngực của suit xanh midnight',1,3,3),
(7,'','images/products/suit-plume-be-hai-hang-khuy-1.webp','Bộ suit màu be hai hàng khuy, ve nhọn, khuy sáng màu',0,4,4),
(8,'','images/products/suit-plume-be-hai-hang-khuy-2.webp','Cận ve nhọn và hàng khuy của suit màu be',1,4,4),
(9,'','images/products/suit-plume-nau-dam-len-lua-1.webp','Bộ suit nâu đậm len pha lụa, hai khuy',0,5,5),
(10,'','images/products/suit-plume-nau-dam-len-lua-2.webp','Cận ve áo và túi ngực của suit nâu đậm',1,5,5),
(11,'','images/products/suit-brunico-xam-sharkskin-1.webp','Bộ suit xám vân sharkskin, hai khuy',0,6,6),
(12,'','images/products/suit-brunico-xam-sharkskin-2.webp','Cận ve áo và túi ngực của suit xám',1,6,6),
(13,'','images/products/suit-brunico-xam-than-xuong-ca-1.webp','Bộ suit xám than vân xương cá, hai khuy',0,7,7),
(14,'','images/products/suit-brunico-xam-than-xuong-ca-2.webp','Cận ve áo và túi ngực của suit xám than',1,7,7),
(15,'','images/products/suit-do-ruou-xuong-ca-quan.webp','Quần suit tím đậm vân xương cá nhìn từ phía sau, túi sau cài khuy',2,1,1),
(16,'','images/products/suit-nau-hai-hang-khuy-quan.webp','Quần suit nâu sọc mảnh nhìn từ phía sau, gấu lật',2,2,2),
(17,'','images/products/suit-navy-ke-o-chim-quan.webp','Quần suit xanh midnight kẻ Glen Plaid nhìn từ phía sau',2,3,3),
(18,'','images/products/suit-plume-be-hai-hang-khuy-quan.webp','Cận cạp quần màu be: đai cài khuy, ly quần và túi chéo khâu tay',2,4,4),
(19,'','images/products/suit-plume-nau-dam-len-lua-quan.webp','Quần suit nâu đậm len pha lụa, ly quần mở, nhìn từ phía trước',2,5,5),
(20,'','images/products/suit-brunico-xam-sharkskin-quan.webp','Quần suit xám sharkskin nhìn từ phía sau, túi sau cài khuy',2,6,6),
(21,'','images/products/suit-brunico-xam-than-xuong-ca-quan.webp','Quần suit xám than xương cá nhìn từ phía sau',2,7,7),
(22,'','images/products/suit-brunico-essential-xanh-midnight-1.webp','Bộ suit xanh midnight trơn vải gabardine, hai khuy',0,8,8),
(23,'','images/products/suit-brunico-essential-xanh-midnight-quan.webp','Quần suit xanh midnight trơn nhìn từ phía sau, gấu lật',1,8,8),
(24,'','images/products/suit-brunico-xam-ke-o-cua-so-1.webp','Bộ suit xám kẻ ô cửa sổ, hai khuy',0,9,9),
(25,'','images/products/suit-brunico-xam-ke-o-cua-so-quan.webp','Quần suit xám kẻ ô cửa sổ nhìn từ phía sau',1,9,9),
(26,'','images/products/suit-brunico-navy-ke-caro-1.webp','Bộ suit xanh navy kẻ carô, hai khuy',0,10,10),
(27,'','images/products/suit-brunico-navy-ke-caro-quan.webp','Quần suit xanh navy kẻ carô nhìn từ phía sau, gấu lật',1,10,10),
(28,'','images/products/suit-brunico-navy-soc-doc-210-1.webp','Bộ suit Brunico xanh navy kẻ sọc dọc, ve chữ K, hai khuy',0,11,11),
(29,'','images/products/suit-brunico-navy-soc-doc-210-quan.webp','Quần suit xanh navy kẻ sọc dọc, mặt trước',1,11,11),
(30,'','images/products/suit-brunico-den-160-1.webp','Bộ suit Brunico đen, ve chữ K, hai khuy, túi nắp',0,12,12),
(31,'','images/products/suit-brunico-den-160-quan.webp','Quần suit đen nhìn từ phía sau, túi sau cài khuy, gấu lật',1,12,12),
(32,'','images/products/suit-brunico-navy-xuong-ca-150-1.webp','Bộ suit Brunico xanh navy họa tiết xương cá, ve chữ K, hai khuy',0,13,13),
(33,'','images/products/suit-brunico-navy-xuong-ca-150-quan.webp','Quần suit xanh navy xương cá nhìn từ phía sau, túi sau cài khuy',1,13,13),
(34,'','images/products/blazer-virgilio-trang-barathea-1.webp','Áo blazer Virgilio trắng ngà, ve nhọn bằng lụa, một khuy',0,14,14),
(35,'','images/products/blazer-virgilio-trang-barathea-2.webp','Người mẫu mặc blazer Virgilio trắng với quần đen và nơ đen',1,14,14),
(36,'','images/products/suit-brunico-navy-glen-plaid-1.webp','Bộ suit Brunico xanh navy họa tiết Glen Plaid, ve chữ V, hai khuy',0,15,15),
(37,'','images/products/suit-brunico-navy-glen-plaid-2.webp','Quần suit xanh navy nhìn từ phía sau, túi sau cài khuy',1,15,15),
(38,'','images/products/blazer-virgilio-bordeaux-nhung-1.webp','Blazer Virgilio nhung cotton màu Bordeaux, ve nhọn, một khuy',0,16,16),
(39,'','images/products/blazer-virgilio-bordeaux-nhung-2.webp','Cận khuy bọc nhung và ve áo của blazer Bordeaux',1,16,16),
(40,'','images/products/tuxedo-den-barathea-ve-sam-1.webp','Tuxedo đen ve cổ sam bằng lụa, một khuy bọc vải',0,17,17),
(41,'','images/products/tuxedo-den-barathea-ve-sam-2.webp','Quần tuxedo đen nhìn từ phía sau, dải satin dọc ống',1,17,17),
(42,'','images/products/tuxedo-policleto-den-1.webp','Tuxedo Policleto đen, ve nhọn phủ satin',0,18,18),
(43,'','images/products/tuxedo-policleto-den-2.webp','Quần tuxedo Policleto nhìn từ phía sau, dải satin dọc ống',1,18,18),
(44,'','images/products/tuxedo-policleto-midnight-1.webp','Tuxedo Policleto xanh midnight, ve nhọn phủ satin đen',0,19,19),
(45,'','images/products/tuxedo-policleto-midnight-2.webp','Quần tuxedo xanh midnight nhìn từ phía sau, dải satin dọc ống',1,19,19),
(46,'','images/products/suit-ba-manh-brunico-navy-windowpane-1.webp','Suit ba mảnh xanh navy kẻ Windowpane, áo vest và gile',0,20,20),
(47,'','images/products/suit-ba-manh-brunico-navy-windowpane-2.webp','Quần suit xanh navy Windowpane nhìn từ phía sau',1,20,20),
(48,'','images/products/suit-lipari-nau-hai-hang-khuy-1.webp','Suit Lipari nâu hai hàng khuy, ve nhọn',0,21,21),
(49,'','images/products/suit-lipari-nau-hai-hang-khuy-2.webp','Quần suit Lipari nâu nhìn nghiêng phía trước, có ly',1,21,21),
(50,'','images/products/suit-lipari-navy-twill-1.webp','Suit Lipari xanh navy hai hàng khuy, ve nhọn',0,22,22),
(51,'','images/products/suit-lipari-navy-twill-2.webp','Quần suit Lipari xanh navy nhìn từ phía sau, túi sau cài khuy',1,22,22),
(52,'','images/products/suit-brunico-navy-windowpane-210-1.webp','Suit Brunico xanh navy kẻ ô Windowpane, ve chữ K, hai khuy',0,23,23),
(53,'','images/products/so-mi-evening-trang-french-cuff-1.webp','Áo sơ mi trắng gấp gọn, nẹp che khuy, cổ tay French Cuff',0,24,24),
(54,'','images/products/so-mi-evening-trang-french-cuff-2.webp','Người mẫu mặc áo sơ mi trắng nhìn từ phía sau, cài khuy măng sét',1,24,24),
(55,'','images/products/so-mi-evening-den-french-cuff-1.webp','Áo sơ mi đen gấp gọn, nẹp che khuy, cổ tay French Cuff',0,25,25),
(56,'','images/products/so-mi-evening-den-french-cuff-2.webp','Người mẫu mặc áo sơ mi đen nhìn từ phía sau, cài khuy măng sét',1,25,25),
(57,'','images/products/so-mi-xanh-navy-1.webp','Áo sơ mi xanh navy gấp gọn, cổ nhọn, khuy xà cừ',0,26,25),
(58,'','images/products/so-mi-xanh-navy-2.webp','Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau',1,26,25),
(59,'','images/products/so-mi-evening-lua-nau-dam-1.webp','Áo sơ mi lụa nâu đậm gấp gọn, nẹp che khuy, cổ tay French Cuff',0,27,26),
(60,'','images/products/so-mi-evening-lua-nau-dam-2.webp','Người mẫu mặc áo sơ mi lụa nâu đậm nhìn từ phía sau',1,27,26),
(61,'','images/products/so-mi-evening-twill-nau-dam-1.webp','Áo sơ mi cotton twill nâu đậm gấp gọn, nẹp che khuy',0,28,27),
(62,'','images/products/so-mi-evening-twill-nau-dam-2.webp','Cận chất vải cotton twill nâu đậm',1,28,27),
(63,'','images/products/so-mi-formal-xanh-da-troi-french-cuff-1.webp','Áo sơ mi xanh da trời gấp gọn, cổ nhọn, cổ tay French Cuff',0,29,28),
(64,'','images/products/so-mi-formal-xanh-da-troi-french-cuff-2.webp','Người mẫu mặc áo sơ mi xanh da trời nhìn từ phía sau, cài khuy măng sét',1,29,28),
(65,'','images/products/so-mi-formal-trang-1.webp','Áo sơ mi trắng gấp gọn, cổ nhọn, cổ tay bo tròn',0,30,29),
(66,'','images/products/so-mi-formal-trang-2.webp','Người mẫu mặc áo sơ mi trắng nhìn từ phía sau',1,30,29),
(67,'','images/products/so-mi-xanh-navy-1.webp','Áo sơ mi xanh navy gấp gọn, cổ nhọn, khuy xà cừ',0,31,30),
(68,'','images/products/so-mi-xanh-navy-2.webp','Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau',1,31,30),
(69,'','images/products/so-mi-evening-den-french-cuff-1.webp','Áo sơ mi đen gấp gọn, nẹp che khuy, cổ tay French Cuff',0,32,30),
(70,'','images/products/so-mi-evening-den-french-cuff-2.webp','Người mẫu mặc áo sơ mi đen nhìn từ phía sau, cài khuy măng sét',1,32,30),
(71,'','images/products/so-mi-chambray-hong-nhat-1.webp','Áo sơ mi chambray hồng nhạt gấp gọn, cổ Spread, khuy xà cừ',0,33,31),
(72,'','images/products/so-mi-chambray-hong-nhat-2.webp','Người mẫu mặc áo sơ mi hồng nhạt nhìn từ phía sau',1,33,31),
(73,'','images/products/so-mi-formal-navy-slim-fit-1.webp','Áo sơ mi xanh navy gấp gọn, cổ Spread, khuy xà cừ',0,34,31),
(74,'','images/products/so-mi-formal-navy-slim-fit-2.webp','Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau',1,34,31),
(75,'','images/products/so-mi-formal-navy-slim-fit-1.webp','Áo sơ mi xanh navy gấp gọn, cổ Spread, khuy xà cừ',0,35,32),
(76,'','images/products/so-mi-formal-navy-slim-fit-2.webp','Người mẫu mặc áo sơ mi xanh navy nhìn từ phía sau',1,35,32),
(77,'','images/products/so-mi-chambray-hong-nhat-1.webp','Áo sơ mi chambray hồng nhạt gấp gọn, cổ Spread, khuy xà cừ',0,36,32),
(78,'','images/products/so-mi-chambray-hong-nhat-2.webp','Người mẫu mặc áo sơ mi hồng nhạt nhìn từ phía sau',1,36,32),
(79,'','images/products/so-mi-fil-a-fil-xanh-nhat-1.webp','Áo sơ mi Fil-à-Fil xanh nhạt gấp gọn, cổ Spread, khuy xà cừ',0,37,33),
(80,'','images/products/so-mi-fil-a-fil-xanh-nhat-2.webp','Người mẫu mặc áo sơ mi Fil-à-Fil xanh nhạt nhìn từ phía sau',1,37,33),
(81,'','images/products/quan-au-tigullio-taupe-1.webp','Quần âu Tigullio màu taupe, mặt trước',0,38,34),
(82,'','images/products/quan-au-tigullio-taupe-2.webp','Cận cạp và túi quần âu Tigullio màu taupe',1,38,34),
(83,'','images/products/quan-au-tigullio-navy-1.webp','Quần âu Tigullio màu xanh navy, mặt trước',0,39,34),
(84,'','images/products/quan-au-tigullio-navy-2.webp','Cận cạp và túi quần âu Tigullio màu xanh navy',1,39,34),
(85,'','images/products/quan-au-tigullio-navy-1.webp','Quần âu Tigullio màu xanh navy, mặt trước',0,40,35),
(86,'','images/products/quan-au-tigullio-navy-2.webp','Cận cạp và túi quần âu Tigullio màu xanh navy',1,40,35),
(87,'','images/products/quan-au-tigullio-taupe-1.webp','Quần âu Tigullio màu taupe, mặt trước',0,41,35),
(88,'','images/products/quan-au-tigullio-taupe-2.webp','Cận cạp và túi quần âu Tigullio màu taupe',1,41,35),
(89,'','images/products/quan-au-elba-trang-nga-1.webp','Quần âu Elba trắng ngà hai ly, mặt trước',0,42,36),
(90,'','images/products/quan-au-elba-trang-nga-2.webp','Cận cạp và hai ly quần Elba trắng ngà',1,42,36),
(91,'','images/products/quan-au-tigullio-sharkskin-taupe-1.webp','Quần âu Tigullio Sharkskin màu taupe, mặt trước',0,43,37),
(92,'','images/products/quan-au-tigullio-sharkskin-taupe-2.webp','Cận cạp quần Tigullio Sharkskin màu taupe',1,43,37),
(93,'','images/products/quan-au-tigullio-gabardine-taupe-1.webp','Quần âu Tigullio Gabardine Mélange màu taupe, mặt trước',0,44,38),
(94,'','images/products/quan-au-tigullio-gabardine-taupe-2.webp','Cận túi sau có khuy cài của quần Tigullio Gabardine',1,44,38),
(95,'','images/products/quan-au-tigullio-zefiro-royal-blue-1.webp','Quần âu Tigullio vải Zefiro xanh Royal Blue, mặt trước',0,45,39),
(96,'','images/products/quan-au-tigullio-zefiro-royal-blue-2.webp','Cận cạp và túi quần Tigullio Zefiro xanh Royal Blue',1,45,39),
(97,'','images/products/quan-au-tigullio-tim-dam-1.webp','Quần âu Tigullio len tím đậm, mặt trước',0,46,40),
(98,'','images/products/quan-au-tigullio-tim-dam-2.webp','Cận đai điều chỉnh và túi phụ có khuy của quần Tigullio tím đậm',1,46,40),
(99,'','images/products/quan-au-elba-zefiro-petroleum-1.webp','Quần âu Elba vải Zefiro xanh Petroleum, mặt trước',0,47,41),
(100,'','images/products/quan-au-elba-zefiro-petroleum-2.webp','Cận cạp và ly quần Elba Zefiro xanh Petroleum',1,47,41),
(101,'','images/products/quan-au-elba-zefiro-taupe-1.webp','Quần âu Elba vải Zefiro màu taupe hai ly, mặt trước',0,48,41),
(102,'','images/products/quan-au-elba-zefiro-taupe-2.webp','Cận cạp và hai ly quần Elba Zefiro màu taupe',1,48,41),
(103,'','images/products/quan-au-elba-zefiro-taupe-1.webp','Quần âu Elba vải Zefiro màu taupe hai ly, mặt trước',0,49,42),
(104,'','images/products/quan-au-elba-zefiro-taupe-2.webp','Cận cạp và hai ly quần Elba Zefiro màu taupe',1,49,42),
(105,'','images/products/quan-au-elba-zefiro-petroleum-1.webp','Quần âu Elba vải Zefiro xanh Petroleum, mặt trước',0,50,42),
(106,'','images/products/quan-au-elba-zefiro-petroleum-2.webp','Cận cạp và ly quần Elba Zefiro xanh Petroleum',1,50,42),
(107,'','images/products/quan-au-elba-iride-xanh-thep-1.webp','Quần âu Elba len Iride xanh thép hai ly, mặt trước',0,51,43),
(108,'','images/products/quan-au-elba-iride-xanh-thep-2.webp','Cận cạp nối dài có khuy và ly quần Elba xanh thép',1,51,43),
(109,'','images/products/ca-vat-lua-xep-ly-xam-hong-1.webp','Cà vạt lụa xếp ly sọc chéo xám chì và hồng',0,52,44),
(110,'','images/products/ca-vat-lua-xep-ly-xam-hong-2.webp','Cận mặt lụa xếp ly xám chì và hồng',1,52,44),
(111,'','images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-1.webp','Cà vạt lụa xếp ly sọc chéo xanh ngọc và xanh navy',0,53,44),
(112,'','images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-2.webp','Cận mặt lụa xếp ly xanh ngọc và xanh navy',1,53,44),
(113,'','images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-1.webp','Cà vạt lụa xếp ly sọc chéo xanh ngọc và xanh navy',0,54,45),
(114,'','images/products/ca-vat-lua-xep-ly-xanh-ngoc-navy-2.webp','Cận mặt lụa xếp ly xanh ngọc và xanh navy',1,54,45),
(115,'','images/products/ca-vat-lua-xep-ly-xam-hong-1.webp','Cà vạt lụa xếp ly sọc chéo xám chì và hồng',0,55,45),
(116,'','images/products/ca-vat-lua-xep-ly-xam-hong-2.webp','Cận mặt lụa xếp ly xám chì và hồng',1,55,45),
(117,'','images/products/ca-vat-tricot-nau-1.webp','Cà vạt lụa dệt kim Tricot màu nâu, đầu nhọn',0,56,46),
(118,'','images/products/ca-vat-tricot-nau-2.webp','Cận mặt dệt kim Tricot màu nâu',1,56,46),
(119,'','images/products/ca-vat-tricot-navy-1.webp','Cà vạt lụa dệt kim Tricot màu xanh navy, đầu nhọn',0,57,46),
(120,'','images/products/ca-vat-tricot-navy-2.webp','Cận mặt dệt kim Tricot màu xanh navy',1,57,46),
(121,'','images/products/ca-vat-tricot-xanh-thep-1.webp','Cà vạt lụa dệt kim Tricot màu xanh thép, đầu nhọn',0,58,46),
(122,'','images/products/ca-vat-tricot-xanh-thep-2.webp','Cận mặt dệt kim Tricot màu xanh thép',1,58,46),
(123,'','images/products/ca-vat-tricot-navy-1.webp','Cà vạt lụa dệt kim Tricot màu xanh navy, đầu nhọn',0,59,47),
(124,'','images/products/ca-vat-tricot-navy-2.webp','Cận mặt dệt kim Tricot màu xanh navy',1,59,47),
(125,'','images/products/ca-vat-tricot-nau-1.webp','Cà vạt lụa dệt kim Tricot màu nâu, đầu nhọn',0,60,47),
(126,'','images/products/ca-vat-tricot-nau-2.webp','Cận mặt dệt kim Tricot màu nâu',1,60,47),
(127,'','images/products/ca-vat-tricot-xanh-thep-1.webp','Cà vạt lụa dệt kim Tricot màu xanh thép, đầu nhọn',0,61,47),
(128,'','images/products/ca-vat-tricot-xanh-thep-2.webp','Cận mặt dệt kim Tricot màu xanh thép',1,61,47),
(129,'','images/products/ca-vat-tricot-xanh-thep-1.webp','Cà vạt lụa dệt kim Tricot màu xanh thép, đầu nhọn',0,62,48),
(130,'','images/products/ca-vat-tricot-xanh-thep-2.webp','Cận mặt dệt kim Tricot màu xanh thép',1,62,48),
(131,'','images/products/ca-vat-tricot-nau-1.webp','Cà vạt lụa dệt kim Tricot màu nâu, đầu nhọn',0,63,48),
(132,'','images/products/ca-vat-tricot-nau-2.webp','Cận mặt dệt kim Tricot màu nâu',1,63,48),
(133,'','images/products/ca-vat-tricot-navy-1.webp','Cà vạt lụa dệt kim Tricot màu xanh navy, đầu nhọn',0,64,48),
(134,'','images/products/ca-vat-tricot-navy-2.webp','Cận mặt dệt kim Tricot màu xanh navy',1,64,48),
(135,'','images/products/khan-cai-tui-det-kim-nau-xam-1.webp','Khăn cài túi dệt kim màu nâu viền xám',0,65,49),
(136,'','images/products/khan-cai-tui-det-kim-nau-xam-2.webp','Cận chất liệu dệt kim nâu và xám',1,65,49),
(137,'','images/products/khan-cai-tui-det-kim-navy-xam-1.webp','Khăn cài túi dệt kim xanh navy viền xám',0,66,49),
(138,'','images/products/khan-cai-tui-det-kim-navy-xam-2.webp','Cận chất liệu dệt kim xanh navy và xám',1,66,49),
(139,'','images/products/khan-cai-tui-det-kim-navy-xam-1.webp','Khăn cài túi dệt kim xanh navy viền xám',0,67,50),
(140,'','images/products/khan-cai-tui-det-kim-navy-xam-2.webp','Cận chất liệu dệt kim xanh navy và xám',1,67,50),
(141,'','images/products/khan-cai-tui-det-kim-nau-xam-1.webp','Khăn cài túi dệt kim màu nâu viền xám',0,68,50),
(142,'','images/products/khan-cai-tui-det-kim-nau-xam-2.webp','Cận chất liệu dệt kim nâu và xám',1,68,50),
(143,'','images/products/that-lung-da-be-van-hat-nau-1.webp','Thắt lưng da bê vân hạt màu nâu, khóa lục giác',0,69,51),
(144,'','images/products/that-lung-da-be-van-hat-nau-2.webp','Người mẫu đeo thắt lưng da nâu với quần âu xám',1,69,51),
(145,'','images/products/that-lung-da-be-van-hat-den-1.webp','Thắt lưng da bê vân hạt màu đen, khóa lục giác',0,70,51),
(146,'','images/products/that-lung-da-be-van-hat-den-2.webp','Người mẫu đeo thắt lưng da đen với quần âu xám',1,70,51),
(147,'','images/products/that-lung-da-be-van-hat-den-1.webp','Thắt lưng da bê vân hạt màu đen, khóa lục giác',0,71,52),
(148,'','images/products/that-lung-da-be-van-hat-den-2.webp','Người mẫu đeo thắt lưng da đen với quần âu xám',1,71,52),
(149,'','images/products/that-lung-da-be-van-hat-nau-1.webp','Thắt lưng da bê vân hạt màu nâu, khóa lục giác',0,72,52),
(150,'','images/products/that-lung-da-be-van-hat-nau-2.webp','Người mẫu đeo thắt lưng da nâu với quần âu xám',1,72,52),
(151,'','images/products/that-lung-nubuck-duc-lo-be-1.webp','Thắt lưng da nubuck đục lỗ màu be, khóa bo góc',0,73,53),
(152,'','images/products/that-lung-nubuck-duc-lo-be-2.webp','Đầu dây và khóa thắt lưng nubuck màu be',1,73,53),
(153,'','images/products/that-lung-nubuck-duc-lo-midnight-1.webp','Thắt lưng da nubuck đục lỗ màu xanh midnight, khóa bo góc',0,74,53),
(154,'','images/products/that-lung-nubuck-duc-lo-midnight-2.webp','Đầu dây và khóa thắt lưng nubuck xanh midnight',1,74,53),
(155,'','images/products/that-lung-nubuck-duc-lo-nau-1.webp','Thắt lưng da nubuck đục lỗ màu nâu, khóa bo góc',0,75,53),
(156,'','images/products/that-lung-nubuck-duc-lo-nau-2.webp','Đầu dây và khóa thắt lưng nubuck màu nâu',1,75,53),
(157,'','images/products/that-lung-nubuck-duc-lo-midnight-1.webp','Thắt lưng da nubuck đục lỗ màu xanh midnight, khóa bo góc',0,76,54),
(158,'','images/products/that-lung-nubuck-duc-lo-midnight-2.webp','Đầu dây và khóa thắt lưng nubuck xanh midnight',1,76,54),
(159,'','images/products/that-lung-nubuck-duc-lo-be-1.webp','Thắt lưng da nubuck đục lỗ màu be, khóa bo góc',0,77,54),
(160,'','images/products/that-lung-nubuck-duc-lo-be-2.webp','Đầu dây và khóa thắt lưng nubuck màu be',1,77,54),
(161,'','images/products/that-lung-nubuck-duc-lo-nau-1.webp','Thắt lưng da nubuck đục lỗ màu nâu, khóa bo góc',0,78,54),
(162,'','images/products/that-lung-nubuck-duc-lo-nau-2.webp','Đầu dây và khóa thắt lưng nubuck màu nâu',1,78,54),
(163,'','images/products/that-lung-nubuck-duc-lo-nau-1.webp','Thắt lưng da nubuck đục lỗ màu nâu, khóa bo góc',0,79,55),
(164,'','images/products/that-lung-nubuck-duc-lo-nau-2.webp','Đầu dây và khóa thắt lưng nubuck màu nâu',1,79,55),
(165,'','images/products/that-lung-nubuck-duc-lo-be-1.webp','Thắt lưng da nubuck đục lỗ màu be, khóa bo góc',0,80,55),
(166,'','images/products/that-lung-nubuck-duc-lo-be-2.webp','Đầu dây và khóa thắt lưng nubuck màu be',1,80,55),
(167,'','images/products/that-lung-nubuck-duc-lo-midnight-1.webp','Thắt lưng da nubuck đục lỗ màu xanh midnight, khóa bo góc',0,81,55),
(168,'','images/products/that-lung-nubuck-duc-lo-midnight-2.webp','Đầu dây và khóa thắt lưng nubuck xanh midnight',1,81,55),
(169,'','images/products/kinh-mat-titan-hai-cau-vuong-1.webp','Kính mát dáng vuông gọng titan bạc hai cầu, tròng đen, nhìn chính diện',0,82,56),
(170,'','images/products/kinh-mat-titan-hai-cau-vuong-2.webp','Kính mát gọng titan bạc nhìn nghiêng',1,82,56),
(171,'','images/products/kinh-mat-titan-phi-cong-vang-1.webp','Kính mát dáng phi công gọng titan vàng, tròng xám đậm, nhìn chính diện',0,83,57),
(172,'','images/products/kinh-mat-titan-phi-cong-vang-2.webp','Kính mát phi công gọng titan vàng nhìn nghiêng',1,83,57);
/*!40000 ALTER TABLE `catalog_productimage` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext DEFAULT NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) unsigned NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES
(23,'accounts','customeraccount'),
(1,'admin','logentry'),
(20,'aftercare','alterationticket'),
(2,'auth','group'),
(3,'auth','permission'),
(4,'auth','user'),
(7,'backoffice','customer'),
(8,'backoffice','servicerequest'),
(13,'catalog','category'),
(14,'catalog','product'),
(15,'catalog','productcolor'),
(16,'catalog','productimage'),
(5,'contenttypes','contenttype'),
(11,'inventory','fabric'),
(12,'inventory','stockmovement'),
(9,'orders','tailoringorder'),
(10,'orders','tailoringorderitem'),
(24,'pages','booking'),
(25,'pages','sitesettings'),
(6,'sessions','session'),
(17,'shop','onlineorder'),
(18,'shop','onlineorderevent'),
(19,'shop','onlineorderitem'),
(21,'support','supportnote'),
(22,'support','supportticket');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=49 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES
(1,'contenttypes','0001_initial','2026-12-03 15:27:42.264518'),
(2,'auth','0001_initial','2026-12-03 15:27:42.382602'),
(3,'accounts','0001_initial','2026-12-03 15:27:42.404309'),
(4,'accounts','0002_customeraccount_phone_index_and_more','2026-12-03 15:27:42.509177'),
(5,'admin','0001_initial','2026-12-03 15:27:42.543732'),
(6,'admin','0002_logentry_remove_auto_add','2026-12-03 15:27:42.552679'),
(7,'admin','0003_logentry_add_action_flag_choices','2026-12-03 15:27:42.572029'),
(8,'backoffice','0001_initial','2026-12-03 15:27:42.580363'),
(9,'backoffice','0002_servicerequest','2026-12-03 15:27:42.596860'),
(10,'backoffice','0003_servicerequest_service_details','2026-12-03 15:27:42.613509'),
(11,'orders','0001_initial','2026-12-03 15:27:42.661332'),
(12,'inventory','0001_initial','2026-12-03 15:27:42.718110'),
(13,'orders','0002_tailoringorderitem_fabric','2026-12-03 15:27:42.745649'),
(14,'backoffice','0004_merge_services','2026-12-03 15:27:42.766578'),
(15,'aftercare','0001_initial','2026-12-03 15:27:42.837194'),
(16,'contenttypes','0002_remove_content_type_name','2026-12-03 15:27:42.879403'),
(17,'auth','0002_alter_permission_name_max_length','2026-12-03 15:27:42.897437'),
(18,'auth','0003_alter_user_email_max_length','2026-12-03 15:27:42.909231'),
(19,'auth','0004_alter_user_username_opts','2026-12-03 15:27:42.921747'),
(20,'auth','0005_alter_user_last_login_null','2026-12-03 15:27:42.942634'),
(21,'auth','0006_require_contenttypes_0002','2026-12-03 15:27:42.944130'),
(22,'auth','0007_alter_validators_add_error_messages','2026-12-03 15:27:42.956400'),
(23,'auth','0008_alter_user_username_max_length','2026-12-03 15:27:42.993795'),
(24,'auth','0009_alter_user_last_name_max_length','2026-12-03 15:27:43.014102'),
(25,'auth','0010_alter_group_name_max_length','2026-12-03 15:27:43.028647'),
(26,'auth','0011_update_proxy_permissions','2026-12-03 15:27:43.038101'),
(27,'auth','0012_alter_user_first_name_max_length','2026-12-03 15:27:43.049606'),
(28,'backoffice','0005_role_groups','2026-12-03 15:27:43.063852'),
(29,'backoffice','0006_customer_account','2026-12-03 15:27:43.083221'),
(30,'backoffice','0007_customer_phone_index_alter_customer_chest_and_more','2026-12-03 15:27:43.239065'),
(31,'catalog','0001_initial','2026-12-03 15:27:43.304211'),
(32,'catalog','0002_import_website_products','2026-12-03 15:27:43.348702'),
(33,'catalog','0003_remove_demo_tryon_images','2026-12-03 15:27:43.366392'),
(34,'catalog','0004_product_detail_fields','2026-12-03 15:27:43.420131'),
(35,'catalog','0005_import_new_design_products','2026-12-03 15:27:43.689949'),
(36,'orders','0003_alter_tailoringorder_measurement_snapshot','2026-12-03 15:27:43.716681'),
(37,'pages','0001_initial','2026-12-03 15:27:43.722842'),
(38,'pages','0002_booking_management','2026-12-03 15:27:43.900143'),
(39,'pages','0003_sitesettings','2026-12-03 15:27:43.908624'),
(40,'pages','0004_booking_account','2026-12-03 15:27:43.949221'),
(41,'pages','0005_remove_booking_unique_active_booking_slot_and_more','2026-12-03 15:27:44.065697'),
(42,'sessions','0001_initial','2026-12-03 15:27:44.082777'),
(43,'shop','0001_initial','2026-12-03 15:27:44.236088'),
(44,'shop','0002_online_order_item_size','2026-12-03 15:27:44.257514'),
(45,'shop','0003_onlineorder_phone_index_alter_onlineorder_phone','2026-12-03 15:27:44.344353'),
(46,'support','0001_initial','2026-12-03 15:27:44.433110'),
(47,'support','0002_supportticket_account','2026-12-03 15:27:44.486987'),
(48,'support','0003_supportticket_phone_index_alter_supportticket_phone','2026-12-03 15:27:44.657988');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `inventory_fabric`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventory_fabric` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `code` varchar(30) NOT NULL,
  `name` varchar(150) NOT NULL,
  `material` varchar(120) NOT NULL,
  `color` varchar(80) NOT NULL,
  `supplier` varchar(150) NOT NULL,
  `image` varchar(100) NOT NULL,
  `stock_quantity` decimal(10,2) NOT NULL,
  `status` varchar(20) NOT NULL,
  `notes` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  CONSTRAINT `fabric_stock_not_negative` CHECK (`stock_quantity` >= 0)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `inventory_fabric` WRITE;
/*!40000 ALTER TABLE `inventory_fabric` DISABLE KEYS */;
INSERT INTO `inventory_fabric` VALUES
(1,'VL-NAVY-120','Wool Navy 120s','Len Merino 120s','Xanh than','Vải Ý Biella (demo)','',25.30,'active','','2026-12-03 15:27:46.398917','2026-12-03 15:27:46.398930'),
(2,'VL-CHAR-150','Wool Charcoal 150s','Len Merino 150s','Xám chì','Vải Ý Biella (demo)','',15.00,'active','','2026-12-03 15:27:46.400150','2026-12-03 15:27:46.400158'),
(3,'LN-GREY-01','Linen Ghi Xám','Linen','Ghi xám','Linen Việt (demo)','',2.40,'active','','2026-12-03 15:27:46.402076','2026-12-03 15:27:46.402084'),
(4,'CT-WHITE-01','Cotton Poplin Trắng','Cotton 100%','Trắng','Dệt Phong Phú (demo)','',38.20,'active','','2026-12-03 15:27:46.402938','2026-12-03 15:27:46.402945'),
(5,'TW-BEIGE-01','Tweed Be Kẻ ô','Len Tweed','Be','Vải Anh (demo)','',0.00,'active','','2026-12-03 15:27:46.403755','2026-12-03 15:27:46.403761');
/*!40000 ALTER TABLE `inventory_fabric` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `inventory_stockmovement`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventory_stockmovement` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `movement_type` varchar(10) NOT NULL,
  `change` decimal(10,2) NOT NULL,
  `balance_before` decimal(10,2) NOT NULL,
  `balance_after` decimal(10,2) NOT NULL,
  `reason` varchar(255) NOT NULL,
  `created_by_name` varchar(150) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `created_by_id` int(11) DEFAULT NULL,
  `fabric_id` bigint(20) NOT NULL,
  `order_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `inventory_stockmovement_created_by_id_9a39cb99_fk_auth_user_id` (`created_by_id`),
  KEY `inventory_stockmovem_fabric_id_701be9c9_fk_inventory` (`fabric_id`),
  KEY `inventory_stockmovem_order_id_12654f30_fk_orders_ta` (`order_id`),
  CONSTRAINT `inventory_stockmovem_fabric_id_701be9c9_fk_inventory` FOREIGN KEY (`fabric_id`) REFERENCES `inventory_fabric` (`id`),
  CONSTRAINT `inventory_stockmovem_order_id_12654f30_fk_orders_ta` FOREIGN KEY (`order_id`) REFERENCES `orders_tailoringorder` (`id`),
  CONSTRAINT `inventory_stockmovement_created_by_id_9a39cb99_fk_auth_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `movement_balance_not_negative` CHECK (`balance_after` >= 0)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `inventory_stockmovement` WRITE;
/*!40000 ALTER TABLE `inventory_stockmovement` DISABLE KEYS */;
INSERT INTO `inventory_stockmovement` VALUES
(1,'in',28.50,0.00,28.50,'Nhập kho đầu kỳ (dữ liệu mẫu)','Phạm Văn Kiên','2026-12-03 15:27:46.399588',3,1,NULL),
(2,'in',15.00,0.00,15.00,'Nhập kho đầu kỳ (dữ liệu mẫu)','Phạm Văn Kiên','2026-12-03 15:27:46.400579',3,2,NULL),
(3,'in',2.40,0.00,2.40,'Nhập kho đầu kỳ (dữ liệu mẫu)','Phạm Văn Kiên','2026-12-03 15:27:46.402520',3,3,NULL),
(4,'in',40.00,0.00,40.00,'Nhập kho đầu kỳ (dữ liệu mẫu)','Phạm Văn Kiên','2026-12-03 15:27:46.403371',3,4,NULL),
(5,'out',-3.20,28.50,25.30,'Xuất vải cho đơn DH00001','Phạm Văn Kiên','2026-12-03 15:27:46.411533',3,1,1),
(6,'out',-1.80,40.00,38.20,'Xuất vải cho đơn DH00001','Phạm Văn Kiên','2026-12-03 15:27:46.412398',3,4,1);
/*!40000 ALTER TABLE `inventory_stockmovement` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `orders_tailoringorder`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders_tailoringorder` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `stage` varchar(30) NOT NULL,
  `status` varchar(20) NOT NULL,
  `measurement_snapshot` longtext NOT NULL,
  `design_notes` longtext NOT NULL,
  `expected_delivery_date` date DEFAULT NULL,
  `actual_delivery_date` date DEFAULT NULL,
  `discount` decimal(13,0) NOT NULL,
  `staff_notes` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `customer_id` bigint(20) NOT NULL,
  `service_request_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `orders_tailoringorde_customer_id_6a39ad7c_fk_backoffic` (`customer_id`),
  KEY `orders_tailoringorde_service_request_id_333b1a4c_fk_backoffic` (`service_request_id`),
  CONSTRAINT `orders_tailoringorde_customer_id_6a39ad7c_fk_backoffic` FOREIGN KEY (`customer_id`) REFERENCES `backoffice_customer` (`id`),
  CONSTRAINT `orders_tailoringorde_service_request_id_333b1a4c_fk_backoffic` FOREIGN KEY (`service_request_id`) REFERENCES `backoffice_servicerequest` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `orders_tailoringorder` WRITE;
/*!40000 ALTER TABLE `orders_tailoringorder` DISABLE KEYS */;
INSERT INTO `orders_tailoringorder` VALUES
(1,'completed','delivered','aes256gcm$KhhpczEFEWIKQVzULltMWkWbeoSSkP03si9GPNO6fKOD2DOxfkwONeOQfPmBPWaTtPHRZCLFox+/BaMt6ucrUV+HNM/4jGF11tckTuttSUf/cW7QgvlgfmY5QBGCPAvjBR/zU3G/YMWA6ZGvFlec6rucp/95kWY8rQ==','','2026-11-28','2026-11-30',200000,'','2026-12-03 15:27:46.406343','2026-12-03 15:27:46.406350',1,1),
(2,'fitting','active','aes256gcm$uhWpFSImIBFVLM6lKIiKDOaFpQ1uAQ7cxzs+8r+SZ6t3BJuauVFfianmwGjWfnpdrYPqTBIoGWt07l1woY14IljEVRCaA/SoreBr5FASxTcaB8A8FqxjP1eBPnbvg7/WXonLJOJLW46+ex393aATDVPiNdedlYduJA==','','2026-12-09',NULL,0,'','2026-12-03 15:27:46.407770','2026-12-03 15:27:46.407778',2,2),
(3,'cutting','active','aes256gcm$lMbZWaT8NA/fJkuhabqhs986igmMnnVvDOJ+RNr0ykOCKzJ5Hk6w2piPEOy3XUJPBmQ+yp0WFSroQLOMf7Clyby5k3PsyomRBpOihOMXwo7fP36G8c1QyNfEOAoZ8OeJccuGLmZ6CRr0mQ8g5NH2EjpqTMsMM5FcF5M=','','2026-12-15',NULL,0,'','2026-12-03 15:27:46.408534','2026-12-03 15:27:46.408542',3,NULL),
(4,'adjustment','active','aes256gcm$wl/a/d25k2ae4WKh639Fcl3KAtwPtBU+VZS0I1FA/uH9tBj7LEklPrC0lCU6SbN3jHuJbJnt0SBaBPW59dfg9yPE0dUS2PCFYWG8ssC4w28vgVHkx1Xa7Jnt+UpErVifMgNMmfq5uyTyf9w0PNSbH496oEkCYJFCwA==','','2026-12-01',NULL,0,'','2026-12-03 15:27:46.409174','2026-12-03 15:27:46.409180',4,NULL),
(5,'received','active','aes256gcm$oxsU8rDyD1n9bZGmARgWwEdB+9NeJLSQPCXNfuv0Ci14E+UEv62xrd7yEMv/KL2I2kz13nUicn96NBpM4Xi6WbBYE9aqyi5GF3XjAnwY6qWkYYxJsXdTRwGoZQ6s9E2AbykpDJQgwCd+2+y4PygOccS6t+IUNpFyqQ==','','2026-12-23',NULL,0,'','2026-12-03 15:27:46.409723','2026-12-03 15:27:46.409729',4,NULL),
(6,'completed','delivered','aes256gcm$ybLUIzEmTEDrL3db82W7jsAUI21ry5+4ChFHzbW4UhCa4TYQh3nTc0rCZZ1vmLeVtkXvxGKCFcmDe/213/KImnJZ9/BH7ZDN6TBz1UfUKXtJVHpISbCwZERjQOz40P3PbqzBKSSfMi2ONr3gH9+x8xjrLUxayRtlwtQ=','','2026-11-13','2026-11-15',0,'','2026-12-03 15:27:46.410316','2026-12-03 15:27:46.410322',3,NULL);
/*!40000 ALTER TABLE `orders_tailoringorder` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `orders_tailoringorderitem`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders_tailoringorderitem` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `product_type` varchar(30) NOT NULL,
  `description` varchar(255) NOT NULL,
  `fabric_name` varchar(200) NOT NULL,
  `quantity` int(10) unsigned NOT NULL CHECK (`quantity` >= 0),
  `unit_price` decimal(13,0) NOT NULL,
  `notes` longtext NOT NULL,
  `order_id` bigint(20) NOT NULL,
  `fabric_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `orders_tailoringorde_order_id_36ae978d_fk_orders_ta` (`order_id`),
  KEY `orders_tailoringorde_fabric_id_4ffff6f0_fk_inventory` (`fabric_id`),
  CONSTRAINT `orders_tailoringorde_fabric_id_4ffff6f0_fk_inventory` FOREIGN KEY (`fabric_id`) REFERENCES `inventory_fabric` (`id`),
  CONSTRAINT `orders_tailoringorde_order_id_36ae978d_fk_orders_ta` FOREIGN KEY (`order_id`) REFERENCES `orders_tailoringorder` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `orders_tailoringorderitem` WRITE;
/*!40000 ALTER TABLE `orders_tailoringorderitem` DISABLE KEYS */;
INSERT INTO `orders_tailoringorderitem` VALUES
(1,'suit','Vest Nam Xanh Than Cổ Điển','Wool Navy 120s',1,8500000,'',1,1),
(2,'shirt','Sơ mi trắng','Cotton Poplin Trắng',1,1200000,'',1,4),
(3,'suit','Suit cưới xám chì','Wool Charcoal 150s',1,12000000,'',2,2),
(4,'jacket','Blazer linen ghi xám','Linen Ghi Xám',1,6500000,'',3,3),
(5,'trousers','Quần âu xanh than','Wool Navy 120s',1,2200000,'',4,1),
(6,'shirt','Sơ mi trắng tay French cuff','Cotton Poplin Trắng',1,1500000,'',5,4),
(7,'suit','Suit xám chì 2 mảnh','Wool Charcoal 150s',1,11000000,'',6,2);
/*!40000 ALTER TABLE `orders_tailoringorderitem` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `pages_booking`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `pages_booking` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `date` date NOT NULL,
  `time` varchar(5) NOT NULL,
  `service` varchar(32) NOT NULL,
  `people` smallint(5) unsigned NOT NULL CHECK (`people` >= 0),
  `name` varchar(120) NOT NULL,
  `phone` longtext NOT NULL,
  `email` varchar(254) NOT NULL,
  `note` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `customer_id` bigint(20) DEFAULT NULL,
  `service_request_id` bigint(20) DEFAULT NULL,
  `source` varchar(20) NOT NULL,
  `staff_notes` longtext NOT NULL,
  `status` varchar(20) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `account_id` bigint(20) DEFAULT NULL,
  `phone_index` varchar(64) NOT NULL,
  `slot_key` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `slot_key` (`slot_key`),
  KEY `pages_booking_customer_id_10fa8b46_fk_backoffice_customer_id` (`customer_id`),
  KEY `pages_booking_service_request_id_51eab501_fk_backoffic` (`service_request_id`),
  KEY `pages_booking_account_id_cd48fd23_fk_accounts_customeraccount_id` (`account_id`),
  KEY `pages_booking_phone_index_8de382cf` (`phone_index`),
  CONSTRAINT `pages_booking_account_id_cd48fd23_fk_accounts_customeraccount_id` FOREIGN KEY (`account_id`) REFERENCES `accounts_customeraccount` (`id`),
  CONSTRAINT `pages_booking_customer_id_10fa8b46_fk_backoffice_customer_id` FOREIGN KEY (`customer_id`) REFERENCES `backoffice_customer` (`id`),
  CONSTRAINT `pages_booking_service_request_id_51eab501_fk_backoffic` FOREIGN KEY (`service_request_id`) REFERENCES `backoffice_servicerequest` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `pages_booking` WRITE;
/*!40000 ALTER TABLE `pages_booking` DISABLE KEYS */;
INSERT INTO `pages_booking` VALUES
(1,'2026-12-03','09:00','bespoke',1,'Trần Quốc Bảo','aes256gcm$cKGFom9zCFXRgm3js/PS9pW0c1ZuE61J3vSzZQr3dJv9MIX3EoI=','bao.demo@example.com','Thử đồ lần 1','2026-12-03 15:27:46.412968',2,NULL,'website','','confirmed','2026-12-03 15:27:46.412985',NULL,'6b0c28c5cfb024b29d9684c9c56967486464d00da6377c4fbd090d0fd95d4e01','2026-12-03 09:00'),
(2,'2026-12-03','14:30','consult',1,'Võ Minh Em','aes256gcm$GA7o5bDO6GmwKlftJBclw1u2ebMDYiv1cRPYnjVHYJKm6xoJoE8=','','Tư vấn vải đồng phục','2026-12-03 15:27:46.413720',5,NULL,'website','','booked','2026-12-03 15:27:46.413733',NULL,'77d55a3ec8b30a6a11b337f8ff5ebc00478ac1f7122aea4c4b9f808d5df0120c','2026-12-03 14:30'),
(3,'2026-12-05','10:00','wedding',1,'Đặng Gia Huy','aes256gcm$FF7QyDYE0XDtTkheFwP+RPGndJCs9roI25OaV9ZOqwoLgycCLrE=','huy.demo@example.com','','2026-12-03 15:27:46.414234',6,NULL,'website','','booked','2026-12-03 15:27:46.414246',NULL,'0f658b8afd94220076108b9548943820eef739c7317841c2d99cb623282902b8','2026-12-05 10:00'),
(4,'2026-12-08','15:30','shirt',1,'Phạm Đức Duy','aes256gcm$BXnjEd1ljrGF7OUoHxPmeoCGIEDvXiS+xJOZNv8oH0kwsoVlIuM=','duy.demo@example.com','','2026-12-03 15:27:46.415580',4,NULL,'website','','confirmed','2026-12-03 15:27:46.415595',NULL,'0610743feb7187b5bbb95caab34a36f911b2ab5cab0fd3a7211fe8f5d0e8baaf','2026-12-08 15:30'),
(5,'2026-11-30','11:00','bespoke',1,'Nguyễn Văn An','aes256gcm$+Fnkp/e0OPod0VsQNOVZ/nPaSAC02Ft0a82hgwDy08HwtJwWqDs=','an.demo@example.com','Nhận đồ','2026-12-03 15:27:46.416125',1,NULL,'website','','visited','2026-12-03 15:27:46.416139',1,'503af68ae2ea9c2043cdd7c98ea94a900d94091007b9c40afba283139039059f','2026-11-30 11:00'),
(6,'2026-12-02','16:30','alteration',1,'Lê Hoàng Cường','aes256gcm$RvwKInE3MbAzSCxlzSukZL86loMYCB5OtBYBnL6Pt2epChfL7OE=','','','2026-12-03 15:27:46.416622',3,NULL,'website','','no_show','2026-12-03 15:27:46.416635',NULL,'4d9651afc1ed0604cb983e308bd5a5caee83a54a8da667c75754f7780c3403eb','2026-12-02 16:30');
/*!40000 ALTER TABLE `pages_booking` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `pages_sitesettings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `pages_sitesettings` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `store_name` varchar(100) NOT NULL,
  `street` varchar(200) NOT NULL,
  `city` varchar(100) NOT NULL,
  `visit_note` varchar(200) NOT NULL,
  `phone` varchar(20) NOT NULL,
  `email` varchar(254) NOT NULL,
  `opening_hours` varchar(200) NOT NULL,
  `instagram_url` varchar(200) NOT NULL,
  `facebook_url` varchar(200) NOT NULL,
  `tiktok_url` varchar(200) NOT NULL,
  `youtube_url` varchar(200) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `updated_by_name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `pages_sitesettings` WRITE;
/*!40000 ALTER TABLE `pages_sitesettings` DISABLE KEYS */;
/*!40000 ALTER TABLE `pages_sitesettings` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `shop_onlineorder`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `shop_onlineorder` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `full_name` varchar(150) NOT NULL,
  `phone` longtext NOT NULL,
  `email` varchar(254) NOT NULL,
  `delivery_method` varchar(10) NOT NULL,
  `address` varchar(255) NOT NULL,
  `note` longtext NOT NULL,
  `payment_method` varchar(10) NOT NULL,
  `payment_status` varchar(10) NOT NULL,
  `status` varchar(12) NOT NULL,
  `subtotal` decimal(13,0) NOT NULL,
  `shipping_fee` decimal(13,0) NOT NULL,
  `staff_notes` longtext NOT NULL,
  `cancel_reason` varchar(255) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `customer_id` bigint(20) NOT NULL,
  `phone_index` varchar(64) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `shop_onlineorder_customer_id_5948d490_fk_backoffice_customer_id` (`customer_id`),
  KEY `shop_onlineorder_phone_index_0b22aabf` (`phone_index`),
  CONSTRAINT `shop_onlineorder_customer_id_5948d490_fk_backoffice_customer_id` FOREIGN KEY (`customer_id`) REFERENCES `backoffice_customer` (`id`),
  CONSTRAINT `online_order_subtotal_ok` CHECK (`subtotal` >= 0),
  CONSTRAINT `online_order_fee_ok` CHECK (`shipping_fee` >= 0)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `shop_onlineorder` WRITE;
/*!40000 ALTER TABLE `shop_onlineorder` DISABLE KEYS */;
INSERT INTO `shop_onlineorder` VALUES
(1,'Nguyễn Văn An','aes256gcm$9ZBKnDWSPWwbeQ0+8sqVewQgn5FgS3CdzKtlyyPP8xK6dBYVbrY=','an.demo@example.com','pickup','','','cod','paid','completed',12900000,0,'','','2026-12-01 02:00:00.000000','2026-12-03 15:27:46.418794',1,'503af68ae2ea9c2043cdd7c98ea94a900d94091007b9c40afba283139039059f'),
(2,'Đặng Gia Huy','aes256gcm$6mJoHgm2P0mHiZOiAY0Z3WTfljxVLpN8OpKmGyYNROEdHkL+BZk=','huy.demo@example.com','ship','60 Ngô Quyền, Sơn Trà, Đà Nẵng','','cod','paid','completed',11900000,30000,'','','2026-11-24 03:00:00.000000','2026-12-03 15:27:46.420740',6,'0f658b8afd94220076108b9548943820eef739c7317841c2d99cb623282902b8'),
(3,'Trần Quốc Bảo','aes256gcm$NgAQAuSmAnjNFpCm2UiZ36824qITasYZvN/2NV5oPH4FeExxV9Q=','bao.demo@example.com','ship','45 Nguyễn Văn Linh, Thanh Khê, Đà Nẵng','','cod','unpaid','confirmed',12500000,30000,'','','2026-12-02 04:00:00.000000','2026-12-03 15:27:46.421929',2,'6b0c28c5cfb024b29d9684c9c56967486464d00da6377c4fbd090d0fd95d4e01'),
(4,'Võ Minh Em','aes256gcm$v2dUal/CJcFIkqvz4UahFiAnD82hQMnlW7SH3VtAZ1SAie4Lrig=','','ship','27 Trần Phú, Hải Châu, Đà Nẵng','','cod','unpaid','pending',11500000,30000,'','','2026-12-03 05:00:00.000000','2026-12-03 15:27:46.423153',5,'77d55a3ec8b30a6a11b337f8ff5ebc00478ac1f7122aea4c4b9f808d5df0120c');
/*!40000 ALTER TABLE `shop_onlineorder` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `shop_onlineorderevent`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `shop_onlineorderevent` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `message` varchar(255) NOT NULL,
  `created_by_name` varchar(150) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `created_by_id` int(11) DEFAULT NULL,
  `order_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `shop_onlineorderevent_created_by_id_91d7d8d4_fk_auth_user_id` (`created_by_id`),
  KEY `shop_onlineorderevent_order_id_90e6a32e_fk_shop_onlineorder_id` (`order_id`),
  CONSTRAINT `shop_onlineorderevent_created_by_id_91d7d8d4_fk_auth_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `shop_onlineorderevent_order_id_90e6a32e_fk_shop_onlineorder_id` FOREIGN KEY (`order_id`) REFERENCES `shop_onlineorder` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `shop_onlineorderevent` WRITE;
/*!40000 ALTER TABLE `shop_onlineorderevent` DISABLE KEYS */;
/*!40000 ALTER TABLE `shop_onlineorderevent` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `shop_onlineorderitem`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `shop_onlineorderitem` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `product_name` varchar(200) NOT NULL,
  `color_name` varchar(60) NOT NULL,
  `unit_price` decimal(12,0) NOT NULL,
  `quantity` int(10) unsigned NOT NULL CHECK (`quantity` >= 0),
  `order_id` bigint(20) NOT NULL,
  `product_id` bigint(20) NOT NULL,
  `size` varchar(10) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `shop_onlineorderitem_order_id_82ae50c8_fk_shop_onlineorder_id` (`order_id`),
  KEY `shop_onlineorderitem_product_id_3cde7479_fk_catalog_product_id` (`product_id`),
  CONSTRAINT `shop_onlineorderitem_order_id_82ae50c8_fk_shop_onlineorder_id` FOREIGN KEY (`order_id`) REFERENCES `shop_onlineorder` (`id`),
  CONSTRAINT `shop_onlineorderitem_product_id_3cde7479_fk_catalog_product_id` FOREIGN KEY (`product_id`) REFERENCES `catalog_product` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `shop_onlineorderitem` WRITE;
/*!40000 ALTER TABLE `shop_onlineorderitem` DISABLE KEYS */;
INSERT INTO `shop_onlineorderitem` VALUES
(1,'Suit Plume tím đậm vân xương cá Super 160\'s','',12900000,1,1,1,'M'),
(2,'Suit Plume nâu sọc mảnh Super 150\'s','',11900000,1,2,2,'M'),
(3,'Suit Brunico xanh midnight kẻ Glen Plaid Super 160\'s','',12500000,1,3,3,'M'),
(4,'Suit Plume hai hàng khuy màu be, len Iride','',11500000,1,4,4,'M');
/*!40000 ALTER TABLE `shop_onlineorderitem` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `support_supportnote`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `support_supportnote` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `kind` varchar(10) NOT NULL,
  `channel` varchar(20) NOT NULL,
  `text` longtext NOT NULL,
  `created_by_name` varchar(150) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `created_by_id` int(11) DEFAULT NULL,
  `ticket_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `support_supportnote_created_by_id_750270b3_fk_auth_user_id` (`created_by_id`),
  KEY `support_supportnote_ticket_id_d4097148_fk_support_s` (`ticket_id`),
  CONSTRAINT `support_supportnote_created_by_id_750270b3_fk_auth_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `support_supportnote_ticket_id_d4097148_fk_support_s` FOREIGN KEY (`ticket_id`) REFERENCES `support_supportticket` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `support_supportnote` WRITE;
/*!40000 ALTER TABLE `support_supportnote` DISABLE KEYS */;
/*!40000 ALTER TABLE `support_supportnote` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `support_supportticket`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `support_supportticket` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `full_name` varchar(150) NOT NULL,
  `phone` longtext NOT NULL,
  `email` varchar(254) NOT NULL,
  `topic` varchar(20) NOT NULL,
  `reference` varchar(20) NOT NULL,
  `message` longtext NOT NULL,
  `transcript` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`transcript`)),
  `source` varchar(10) NOT NULL,
  `status` varchar(15) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `resolved_at` datetime(6) DEFAULT NULL,
  `assigned_to_id` int(11) DEFAULT NULL,
  `customer_id` bigint(20) DEFAULT NULL,
  `account_id` bigint(20) DEFAULT NULL,
  `phone_index` varchar(64) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `support_supportticket_assigned_to_id_1b1ae160_fk_auth_user_id` (`assigned_to_id`),
  KEY `support_supportticke_customer_id_3156587f_fk_backoffic` (`customer_id`),
  KEY `support_supportticke_account_id_0186b134_fk_accounts_` (`account_id`),
  KEY `support_supportticket_phone_index_0e1a6b31` (`phone_index`),
  CONSTRAINT `support_supportticke_account_id_0186b134_fk_accounts_` FOREIGN KEY (`account_id`) REFERENCES `accounts_customeraccount` (`id`),
  CONSTRAINT `support_supportticke_customer_id_3156587f_fk_backoffic` FOREIGN KEY (`customer_id`) REFERENCES `backoffice_customer` (`id`),
  CONSTRAINT `support_supportticket_assigned_to_id_1b1ae160_fk_auth_user_id` FOREIGN KEY (`assigned_to_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `support_supportticket` WRITE;
/*!40000 ALTER TABLE `support_supportticket` DISABLE KEYS */;
INSERT INTO `support_supportticket` VALUES
(1,'Trần Quốc Bảo','aes256gcm$+r6/FEAjjSr2mBjZ7G0Mn9U5fUZQOrwPGYx79APFyocDyp8CM+k=','','tailoring','','Cho mình hỏi khi nào thử đồ lần 2?','[]','form','new','2026-12-03 15:27:46.427254','2026-12-03 15:27:46.427262',NULL,NULL,2,NULL,'6b0c28c5cfb024b29d9684c9c56967486464d00da6377c4fbd090d0fd95d4e01'),
(2,'Khách vãng lai (demo)','aes256gcm$i82dHBnDn89jDiT0GABv/Z5f1o/gUkCWoZ15s7QL9Udaag5PZRI=','','product','','Shop còn vest size 50 không?','[]','chatbot','resolved','2026-12-03 15:27:46.427911','2026-12-03 15:27:46.427919','2026-12-03 15:27:45.438881',2,NULL,NULL,'d362063a03cb829027c5ff86d9954ef7a31ca3cefad5b61f4df78634ff410001');
/*!40000 ALTER TABLE `support_supportticket` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

