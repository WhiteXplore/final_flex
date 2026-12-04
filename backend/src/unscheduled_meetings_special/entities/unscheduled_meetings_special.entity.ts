import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
} from 'typeorm';

@Entity('unscheduled_meetings_special')
export class UnscheduledMeetingsSpecial {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ type: 'int' })
  class_id: number;

  @Column({
    type: 'int',
    nullable: true,
    default: null,
  })
  college_branch_id: number | null;

  @Column({ type: 'varchar', length: 100 })
  course_code: string;

  @Column({ type: 'int' })
  course_id: number;

  @Column({ type: 'int' })
  class_size: number;

  @Column({ type: 'varchar', length: 255 })
  faculty_name: string;

  @Column({ type: 'int' })
  program_id: number;

  @Column({ type: 'varchar', length: 100 })
  program_code: string;

  @Column({ type: 'varchar', length: 50 })
  type: string;

  @Column({ type: 'text' })
  hours: string;

  @Column({ type: 'text' })
  reason: string;

  @Column({ type: 'varchar', length: 20 })
  school_year: string;

  @Column({ type: 'varchar', length: 10 })
  semester: string;

  @CreateDateColumn({ type: 'timestamp' })
  created_at: Date;
}
