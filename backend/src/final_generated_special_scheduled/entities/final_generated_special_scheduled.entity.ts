import { Entity, Column, PrimaryGeneratedColumn } from 'typeorm';

@Entity('final_generated_special_scheduled')
export class FinalGeneratedSpecialScheduled {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ type: 'int', nullable: true })
  class_id: number;

  @Column({ type: 'varchar', length: 50, nullable: true })
  set_name: string;

  @Column({ type: 'int', nullable: true })
  course_level: number;

  @Column({ type: 'varchar', length: 50, nullable: true })
  course_code: string;

  @Column({ type: 'int', nullable: true })
  course_id: number;

  @Column({ type: 'int', nullable: true })
  program_id: number;

  @Column({ type: 'varchar', length: 255, nullable: true })
  program_name: string;

  @Column({ type: 'varchar', length: 50, nullable: true })
  program_code: string;

  @Column({ type: 'varchar', length: 50, nullable: true })
  program_category: string;

  @Column({ type: 'int', nullable: true })
  institute_id: number;

  @Column({ type: 'varchar', length: 50, nullable: true })
  type: string; // Lecture, Lab, etc.

  @Column({ type: 'varchar', length: 50, nullable: true })
  day: string; // e.g., Monday

  @Column({ type: 'int', nullable: true })
  week_number: number;

  @Column({ type: 'int', nullable: true })
  meeting_index: number;

  @Column({ type: 'int', nullable: true })
  meetings_total: number;

  @Column({ type: 'float', nullable: true })
  start_hour: number; // allows 16.5, 14.25, etc.

  @Column({ type: 'float', nullable: true })
  duration: number;

  @Column({ type: 'varchar', length: 50, nullable: true })
  time_slot: string;

  @Column({ type: 'float', nullable: true })
  counted_hours: number;

  @Column({ type: 'float', nullable: true })
  course_total_hours: number;

  @Column({ type: 'int', nullable: true })
  room_id: number;

  @Column({ type: 'varchar', length: 100, nullable: true })
  room_name: string;

  @Column({ type: 'varchar', length: 50, nullable: true })
  room_type: string;

  @Column({ type: 'int', nullable: true })
  room_capacity: number;

  @Column({ type: 'int', nullable: true })
  class_size: number;

  @Column({ type: 'varchar', length: 50, nullable: true })
  schedule_type: string;

  @Column({ type: 'int', nullable: true })
  faculty_id: number;

  @Column({ type: 'varchar', length: 255, nullable: true })
  faculty_name: string;

  @Column({ type: 'varchar', length: 255, nullable: true })
  employment_type: string;

  @Column({ type: 'int', nullable: true })
  college_branch_id: number;
  @Column({ type: 'varchar', length: 20, nullable: true })
  school_year: string;

  @Column({ type: 'varchar', length: 10, nullable: true })
  semester: string;
}
