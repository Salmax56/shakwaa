
-- Database creation

create database complaint_system;
use complaint_system;

create table attachment(
attachment_id int primary key identity(1,1),
complaint_id int not null,
file_name varchar(255) not null,
file_type varchar(50),
file_size int,
upload_date datetime default current_timestamp
);
create table notification(
notification_id int primary key identity(1,1),
complaint_id int not null,
user_id int not null,
message text not null,
type varchar(20) check( type in('Email','SMS')),
sent_date datetime default current_timestamp
);
create table department(
department_id int primary key identity(1,1),
department_name  varchar(100) not null,
contact_person varchar(100),
email varchar(100)
);
create table users (
user_id int primary key identity(1,1),
national_id varchar(20) unique not null,
full_name  varchar(100) not null,
email  varchar(100)  unique not null,
phone  varchar(20) ,
password_hash varchar(255) not null,
registration_date datetime default current_timestamp );


create table complaint(
complaint_id int primary key identity(1,1),
user_id int not null,
submission_date datetime default current_timestamp,
status varchar(30),
category varchar(50)
);

create table comment(
id int primary key identity(1,1),
complaint_id int not null,
user_id int not null,
comment_text text not null,
attachments varchar(255),
is_internal bit default 8,
created_at datetime default current_timestamp);

create table audit_trail(
audit_id int primary key identity(1,1),
complaint_id int not null,
user_id int not null,
action varchar(100) not null,
old_value text,
new_value text,
ip_address varchar(45),
created_at datetime default current_timestamp);


create table admin(
admin_id int primary key identity(1,1),
name varchar(100)  not null,
email varchar(100) unique not null,
role varchar(50),
department_id int not null);

insert into admin ( name , email, role, department_id,password) values ('admin','admin2@mail.com','admin','1','password');

alter table complaint add foreign key (user_id) references users(user_id);
alter table complaint add foreign key (department_id) references department(department_id);
alter table comment add foreign key (complaint_id) references complaint (complaint_id);
alter table comment add foreign key (user_id) references users(user_id);

-- Step 1: Add the column

ALTER TABLE admin
ADD password varchar(20);

-- Step 2: Add the foreign key
ALTER TABLE complaint
ADD FOREIGN KEY (department_id) REFERENCES department(department_id);

